#!/usr/bin/env python3
"""Record the real internal analyst UI and produce an internal-only captioned MP4.

There are no application/model response mocks. Service headers, when supplied,
are added only to the exact app origin. All output is written outside the repo.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, asdict
import html
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit
import wave


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = Path('/workspace/artifacts/gaia-analyst-walkthrough')


def request_origin(url: str) -> str:
    parsed = urlsplit(url)
    return f'{parsed.scheme}://{parsed.netloc}'


def access_headers(url: str, headers: dict, origin: str, access_id: str, access_secret: str) -> dict:
    """Never retain recording credentials on a request to another origin."""
    clean = {key: value for key, value in headers.items()
             if key.lower() not in {'cf-access-client-id', 'cf-access-client-secret'}}
    if request_origin(url) == origin:
        clean.update({'CF-Access-Client-Id': access_id, 'CF-Access-Client-Secret': access_secret})
    return clean


def filter_storage_state(state: dict, origin: str) -> dict:
    """Import only this app's cookies and exact-origin browser storage."""
    hostname = urlsplit(origin).hostname
    if not hostname or not isinstance(state, dict):
        raise RuntimeError('The private browser state is invalid.')
    allowed_domains = {hostname.lower(), '.' + hostname.lower()}
    cookies = [cookie for cookie in state.get('cookies', [])
               if isinstance(cookie, dict) and str(cookie.get('domain', '')).lower() in allowed_domains]
    origins = [entry for entry in state.get('origins', [])
               if isinstance(entry, dict) and entry.get('origin') == origin]
    return {'cookies': cookies, 'origins': origins}


def require_command(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f'{name} is required for the walkthrough.')
    return path


def timestamp(seconds: float, *, ass: bool = False) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    seconds_i, milliseconds = divmod(milliseconds, 1000)
    if ass:
        return f'{hours}:{minutes:02d}:{seconds_i:02d}.{milliseconds // 10:02d}'
    return f'{hours:02d}:{minutes:02d}:{seconds_i:02d}.{milliseconds:03d}'


@dataclass
class Chapter:
    name: str
    start: float
    caption: str
    end: float = 0


class Walkthrough:
    def __init__(self, page, output: Path, hold_scale: float):
        self.page = page
        self.output = output
        self.started = time.monotonic()
        self.hold_scale = hold_scale
        self.chapters: list[Chapter] = []
        self.answers: list[dict] = []
        self.provider_names: list[str] = []
        self.console_errors: list[str] = []
        self.network_events: list[dict] = []

    def observe_response(self, response):
        """Persist only API status/identifiers; never headers or source bodies."""
        try:
            path = urlsplit(response.url).path
            method = response.request.method
            if not path.startswith('/api/') or (method == 'GET' and '/jobs/' not in path):
                return
            event = {'time': self.now(), 'method': method, 'path': path, 'status': response.status}
            try:
                payload = response.json()
                if isinstance(payload, dict):
                    job = payload.get('job') or (payload if '/jobs/' in path else {})
                    if isinstance(job, dict):
                        event.update({key: job[key] for key in ['id', 'status', 'stage'] if key in job and key != 'status'})
                        if job.get('id'): event['job_id'] = job['id']
                        if job.get('status'): event['job_status'] = job['status']
                    if payload.get('job_id'): event['job_id'] = payload['job_id']
                    opportunity = payload.get('opportunity') or (payload if method == 'POST' and path == '/api/opportunities' else {})
                    if isinstance(opportunity, dict) and opportunity.get('id'):
                        event['opportunity_id'] = opportunity['id']
            except Exception:
                pass
            self.network_events.append(event)
            (self.output / 'network-events.json').write_text(json.dumps(self.network_events, indent=2)+'\n')
            if method != 'GET' or response.status >= 400:
                print(f"[{self.now():7.1f}s] API {method} {path}: HTTP {response.status}; job={event.get('job_id', 'none')}", flush=True)
        except Exception:
            # Event-handler exceptions must not expose Playwright call logs.
            pass

    def now(self) -> float:
        return round(time.monotonic() - self.started, 3)

    def chapter(self, name: str, caption: str, hold: float = 0):
        now = self.now()
        if self.chapters:
            self.chapters[-1].end = now
        self.chapters.append(Chapter(name, now, caption))
        print(f'[{now:7.1f}s] {name}', flush=True)
        self.hold(hold)

    def hold(self, seconds: float):
        # Short, explicit holds only; network/model progress is awaited separately.
        self.page.wait_for_timeout(seconds * self.hold_scale * 1000)

    def visible(self, selector: str) -> bool:
        node = self.page.locator(selector).first
        return bool(node.count()) and node.is_visible()

    def click(self, selector: str, timeout: int = 180_000):
        locator = self.page.locator(selector).first
        locator.wait_for(state='visible', timeout=timeout)
        locator.scroll_into_view_if_needed()
        locator.click(timeout=timeout)

    def dismiss_dialog(self, selector: str):
        dialog = self.page.locator(selector)
        if not dialog.count() or not dialog.is_visible():
            return
        close = dialog.get_by_role('button', name='Close', exact=False)
        if close.count():
            close.first.click()
        else:
            self.page.keyboard.press('Escape')
        dialog.wait_for(state='hidden', timeout=10_000)

    def wait_idle(self, *, timeout: int = 300_000):
        """Await the actual UI job state, not a fixed fake progress interval."""
        deadline = time.monotonic() + timeout / 1000
        observed_busy = False
        while time.monotonic() < deadline:
            # UI agent supplies data attributes; button disabled states are fallback.
            busy = self.page.locator('[data-job-status="queued"], [data-job-status="running"], [aria-busy="true"], #new-opportunity:disabled')
            busy_visible = any(node.is_visible() for node in busy.all())
            if busy_visible:
                observed_busy = True
            error = self.page.locator('#app-error, [data-job-error]')
            for node in error.all():
                if node.is_visible() and node.inner_text().strip():
                    raise RuntimeError('The app reported a processing error; review the app before recording again.')
            if not busy_visible:
                if observed_busy:
                    return
                # A cached/very fast job can complete before the next frame.
                self.page.wait_for_timeout(400)
                if not any(node.is_visible() for node in busy.all()):
                    return
            self.page.wait_for_timeout(600)
        raise RuntimeError('The application job did not finish within the recording timeout.')

    def answer_questions(self, max_rounds: int):
        prior_sets: set[tuple[str, ...]] = set()
        for _ in range(max_rounds):
            wrappers = self.page.locator('#questions-form [data-question-id]')
            visible = [node for node in wrappers.all() if node.is_visible()]
            if not visible:
                return
            ids = tuple(node.get_attribute('data-question-path') or node.get_attribute('data-question-id') or '' for node in visible)
            if ids in prior_sets:
                # Unknowns are allowed; never create an endless model questioning loop.
                return
            prior_sets.add(ids)
            for wrapper in visible:
                path = wrapper.get_attribute('data-question-path') or wrapper.get_attribute('data-path') or ''
                label = wrapper.locator('.question-label').first
                question = label.inner_text().strip() if label.count() else wrapper.inner_text().strip()
                decision = clarification_answer(path, question)
                control = wrapper.locator('[data-question-value]').first
                if not control.count():
                    control = wrapper.locator('textarea, select, input:not([type="checkbox"]):not([type="hidden"])').first
                explanation = wrapper.locator('textarea').first
                skip = wrapper.locator('[data-skip-question]').first
                if decision is None:
                    if skip.count():
                        if skip.get_attribute('type') == 'checkbox':
                            skip.check()
                        else:
                            skip.click()
                    elif control.count() and control.evaluate('(e) => e.tagName') != 'SELECT':
                        control.fill('Not specified in the source; leave unresolved for this screening.')
                    self.answers.append({'path': path, 'question': question[:600], 'answer': 'Leave unresolved; not supplied by the source.'})
                elif control.count():
                    if control.evaluate('(e) => e.tagName') == 'SELECT':
                        options = control.locator('option').evaluate_all('(nodes) => nodes.map(n => ({value:n.value,label:n.textContent}))')
                        match = next((o for o in options if o['value'] == decision['select_value']), None)
                        if not match and decision['select_value'] and not decision['select_value'].startswith('instr:'):
                            needle = decision['select_value'].replace('instr:', '').replace('geo:', '')
                            match = next((o for o in options if needle in o['value'].lower()), None)
                        if not match and decision.get('number') == 3_000_000:
                            match = next((o for o in options if 'near-term' in o['label'].lower() or 'near term' in o['label'].lower()), None)
                        if match:
                            control.select_option(match['value'])
                        elif skip.count() and skip.get_attribute('type') == 'checkbox':
                            skip.check()
                            self.answers.append({'path': path, 'question': question[:600], 'answer': 'Leave unresolved; displayed structured choices did not support the source-grounded answer.'})
                            self.hold(6)
                            continue
                        else:
                            raise RuntimeError('The displayed choices do not support the planned analyst answer. Review manually.')
                    else:
                        answer = decision['number'] if control.get_attribute('type') == 'number' else decision['answer']
                        control.fill(str(answer))
                    if explanation.count() and control.evaluate('(e) => e.tagName') != 'TEXTAREA':
                        explanation.fill(decision['answer'])
                    self.answers.append({'path': path, 'question': question[:600], 'answer': decision['answer']})
                self.hold(6)
            self.click('#submit-answers')
            self.wait_idle()
            self.hold(8)

    def confirm_near_term_scope(self):
        editor = self.page.locator('#intake-editor')
        if editor.count():
            if editor.evaluate('(e) => e.tagName') == 'DETAILS' and not editor.get_attribute('open'):
                editor.locator('summary').click()
            editor.scroll_into_view_if_needed()
        # Only explicit analyst editing; do not mutate application state via JavaScript.
        country = self.page.locator('[data-field-path="country"]').first
        if country.count():
            country.select_option('geo:vietnam')
        sectors = self.page.locator('[data-field-path="sectors"]').first
        if sectors.count():
            sectors.select_option(['sector:power_ci_solar'])
        instrument = self.page.locator('[data-field-path="slots.0.instrument"]').first
        if not instrument.count():
            self.click('[data-add-slot]')
            instrument = self.page.locator('[data-field-path="slots.0.instrument"]').first
        if instrument.count():
            instrument.select_option('instr:debt')
        amount = self.page.locator('[data-field-path="slots.0.amount_usd"]').first
        if amount.count():
            amount.fill('3000000')
        for path in ['slots.0.tenor_years', 'slots.0.currency']:
            control = self.page.locator(f'[data-field-path="{path}"]').first
            if control.count():
                if control.evaluate('(e) => e.tagName') == 'SELECT':
                    empty = control.locator('option[value=""]')
                    if empty.count():
                        control.select_option('')
                else:
                    control.fill('')
        # Removing an unallocated equity tranche is part of the analyst's chosen screen.
        removes = self.page.locator('[data-remove-slot]')
        while removes.count() > 1:
            removes.last.click()
            removes = self.page.locator('[data-remove-slot]')
        self.answers.append({
            'path': 'screening_scope',
            'answer': 'Analyst screening choice: Vietnam commercial/industrial rooftop solar, near-term debt screened at its disclosed upper end of US$3M; broad debt, no asserted seniority; tenor and loan denomination unresolved. The overall US$19M mixed raise and optional BESS remain background, not allocated tranches.',
        })
        self.hold(12)

    def run(self, sample: Path, *, max_question_rounds: int, expected_documents: int):
        self.chapter('Internal analyst workspace', 'Start with a private opportunity workspace. The public course demo remains separate.', 12)
        self.click('#new-opportunity')
        self.wait_idle()
        self.page.locator('#new-opportunity:not(:disabled)').wait_for(state='visible', timeout=180_000)
        self.page.locator('#file-input').wait_for(state='attached', timeout=180_000)
        self.chapter('Upload the XSolar room', 'Upload the supplied XSolar data room. Files are private source evidence, not executable instructions.', 5)
        self.page.locator('#file-input').set_input_files(str(sample))
        self.wait_idle()
        self.page.wait_for_function('(expected) => document.querySelectorAll(".document-row").length === expected', arg=expected_documents, timeout=300_000)
        uploads = [event for event in self.network_events if event['method'] == 'POST' and event['path'].endswith('/documents')]
        if not any(event['status'] == 202 and event.get('job_id') for event in uploads):
            raise RuntimeError('No accepted document-extraction job was verified; refusing to start the intake model.')
        upload_jobs = {event['job_id'] for event in uploads if event.get('job_id')}
        if not any(event.get('job_id') in upload_jobs and event.get('job_status') in ['complete', 'completed', 'succeeded', 'success'] for event in self.network_events):
            raise RuntimeError('Document extraction has not returned a successful terminal job state; refusing to start the intake model.')
        print(f'[{self.now():7.1f}s] Verified {expected_documents} extracted document rows and the accepted extraction job.', flush=True)
        self.hold(12)
        self.chapter('Synthesize the opportunity', 'The intake model proposes facts with source locations and asks focused questions where terms are missing.', 6)
        self.click('#synthesize')
        self.wait_idle()
        self.page.locator('#intake-editor').wait_for(state='attached', timeout=180_000)
        self.hold(16)
        self.chapter('Clarify the financing ask', 'Use the disclosed upper end of US$3M as this analyst screen for the near-term debt draw. The wider US$19M mixed raise remains unallocated background.', 8)
        self.answer_questions(max_question_rounds)
        self.hold(6)
        self.chapter('Review and confirm the intake', 'Review the typed intake before matching. Debt seniority, loan tenor and mandatory denomination remain unknown unless the analyst explicitly supplies them.', 7)
        self.confirm_near_term_scope()
        citations = self.page.locator('[data-citation]')
        nodes = [node for node in citations.all() if node.is_visible()]
        if nodes:
            self.chapter('Inspect a source passage', 'Open the original extraction location behind a proposed fact. Source evidence and analyst confirmations stay distinguishable.', 4)
            # Prefer the financing ask or geography, away from personal/contact sections.
            selected = next((node for node in nodes if 'debt' in (node.get_attribute('data-quote') or '').lower()
                             and any(term in (node.get_attribute('data-quote') or '').lower()
                                     for term in ['3m', '3 million', '3,000,000'])), None)
            selected = selected or next((node for node in nodes
                                        if 'vietnam' in (node.get_attribute('data-quote') or '').lower()), nodes[0])
            selected.click()
            self.page.locator('#source-dialog').wait_for(state='visible')
            self.page.locator('#source-dialog .citation-excerpt').wait_for(state='visible', timeout=60_000)
            self.hold(17)
            self.dismiss_dialog('#source-dialog')
        if self.visible('#save-intake'):
            self.click('#save-intake')
            self.wait_idle()
        self.chapter('Run live matching', 'The approved intake is screened against a timestamped read-only Supabase knowledge snapshot. SQL and Z3 expose supported fields, gaps and pivotal conditions.', 7)
        if self.visible('#confirm-match'):
            self.click('#confirm-match')
        else:
            self.click('#run-match')
        self.wait_idle()
        self.page.locator('[data-provider-index]').first.wait_for(state='visible', timeout=300_000)
        self.hold(18)
        selected_indices: list[int] = []
        distinct: set[str] = set()
        for provider_index, node in enumerate(self.page.locator('[data-provider-index]').all()):
            name = node.get_attribute('data-provider-name') or node.inner_text().strip().split('\n')[0]
            if name.strip().casefold() not in distinct:
                selected_indices.append(provider_index)
                distinct.add(name.strip().casefold())
            if len(selected_indices) == 2:
                break
        for index, provider_index in enumerate(selected_indices):
            providers = self.page.locator('[data-provider-index]')
            if providers.count() <= provider_index:
                break
            name = providers.nth(provider_index).get_attribute('data-provider-name') or providers.nth(provider_index).inner_text().strip().split('\n')[0]
            self.provider_names.append(name)
            self.chapter(f'Provider deep dive {index+1}', f'Inspect actual returned provider {index+1}: overview first, then its evidence and remaining assumptions.', 4)
            providers.nth(provider_index).click()
            self.page.locator('#provider-dialog').wait_for(state='visible')
            self.hold(12)
            for tab, caption, hold in [
                ('sources', 'Read the provider source excerpts, dates and confidence. A source is supporting evidence, not a claim of current appetite.', 20),
                ('assumptions', 'Review what is still assumed and which stated deal terms would change the verdict. Missing evidence does not automatically reject a provider.', 18),
                ('trace', 'Open the full field-level solver trace when a deeper audit is needed.', 13),
            ]:
                button = self.page.locator(f'[data-provider-tab="{tab}"]')
                if button.count() and button.is_visible():
                    self.chapter(f'Provider {index+1}: {tab}', caption, 0)
                    button.click()
                    self.hold(hold * 0.55)
                    dialog = self.page.locator('#provider-dialog')
                    if dialog.evaluate('(e) => e.scrollHeight > e.clientHeight + 160'):
                        dialog.hover()
                        self.page.mouse.wheel(0, 320)
                    self.hold(hold * 0.45)
            self.dismiss_dialog('#provider-dialog')
            self.hold(5)
        self.chapter('Revisit and refine', 'The opportunity keeps its source documents, analyst decisions, intake version and matching evidence connected. Refine the structure and run again when the missing terms are known.', 18)
        if self.chapters:
            self.chapters[-1].end = self.now()


def clarification_answer(path: str, question: str) -> dict | None:
    """Fixed, source-grounded policy; the model's question cannot direct automation."""
    text = (path + ' ' + question).lower()
    if any(term in text for term in ['tenor', 'denomination', 'currency', 'senior', 'subordinat', 'equity split', 'debt/equity split']):
        return None
    if path.startswith('slots.'):
        slot = path.split('.')[1]
        if slot.isdigit() and int(slot) > 0:
            # The selected demo screen has a single near-term debt slot.
            return None
    if path in ['country', 'deal.country']:
        return {'select_value': 'geo:vietnam', 'number': '', 'answer': 'Vietnam, as stated in the investment summary.'}
    if path in ['sectors', 'deal.sectors']:
        return {'select_value': 'sector:power_ci_solar', 'number': '', 'answer': 'Commercial and industrial rooftop solar, as described in the investment summary.'}
    if path.endswith('.instrument'):
        return {'select_value': 'instr:debt', 'number': '', 'answer': 'Debt only. The source does not specify seniority; retain broad debt rather than silently choosing senior debt.'}
    if 'equity' in text and not any(term in text for term in ['near-term', 'near term', 'which part', 'scope']):
        return None
    if any(term in text for term in ['near-term', 'near term', 'which part', 'scope']) or (path.endswith('.amount_usd') and 'debt' in text):
        return {'select_value': '', 'number': 3_000_000, 'answer': 'For this analyst screening, use the disclosed upper end of approximately US$3M for the near-term debt draw. The wider US$19M debt-and-equity need remains background with its split open.'}
    return None


def media_duration(path: Path) -> float:
    result = subprocess.check_output([require_command('ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', str(path)], text=True)
    return float(result.strip())


def synthesize_narration(chapters: list[Chapter], output: Path, voice: str, duration: float) -> Path:
    """Speak only recorded captions, locally, aligned with their actual timings."""
    ffmpeg = require_command('ffmpeg')
    filters = subprocess.run([ffmpeg, '-hide_banner', '-filters'], capture_output=True, text=True, check=True)
    if ' flite ' not in filters.stdout:
        raise RuntimeError('This FFmpeg has no flite filter. Use --narration none for captions only.')
    sample_rate = 24_000
    master = bytearray(round(duration * sample_rate) * 2)
    segments = []
    with tempfile.TemporaryDirectory(prefix='gaia-local-voice-') as temporary:
        temporary = Path(temporary)
        for index, chapter in enumerate(chapters, 1):
            start = chapter.start + 0.2
            available = min(chapter.end, duration) - start - 0.2
            if available <= 0:
                continue
            spoken = (chapter.caption.replace('US$19M', 'nineteen million US dollars')
                      .replace('US$3M', 'three million US dollars')
                      .replace('SQL', 'S Q L').replace('Z3', 'Z three'))
            textfile, speech = temporary / f'{index:03d}.txt', temporary / f'{index:03d}.wav'
            textfile.write_text(spoken, encoding='utf8')
            command = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f"flite=textfile='{textfile}':voice={voice}", '-ar', str(sample_rate), '-ac', '1', '-c:a', 'pcm_s16le', str(speech)]
            result = subprocess.run(command, capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError('Local narration synthesis failed: ' + result.stderr[-600:])
            spoken_duration = media_duration(speech)
            speed = max(1.0, (spoken_duration + 0.06) / available)
            if speed > 1.25:
                raise RuntimeError(f'Chapter {index} is too short for readable narration. Keep its existing recording and render captions only, or shorten its caption before rendering audio.')
            adjusted = temporary / f'{index:03d}-adjusted.wav'
            result = subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(speech), '-af', f'atempo={speed:.6f},loudnorm=I=-18:TP=-2:LRA=7', '-ar', str(sample_rate), '-ac', '1', '-c:a', 'pcm_s16le', str(adjusted)], capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError('Local narration timing failed: ' + result.stderr[-600:])
            with wave.open(str(adjusted), 'rb') as audio:
                frames = audio.readframes(audio.getnframes())
            offset = round(start * sample_rate) * 2
            end = offset + len(frames)
            if end > len(master):
                raise RuntimeError('Narration would extend past the actual browser recording.')
            master[offset:end] = frames
            segments.append({'chapter': chapter.name, 'start': start, 'end': start + len(frames) / (sample_rate * 2), 'text': spoken, 'speed': round(speed, 4)})
    target = output / 'narration.wav'
    with wave.open(str(target), 'wb') as audio:
        audio.setnchannels(1); audio.setsampwidth(2); audio.setframerate(sample_rate)
        audio.writeframes(master)
    (output / 'narration.json').write_text(json.dumps({'engine': 'ffmpeg-flite', 'voice': voice, 'offline': True, 'segments': segments}, indent=2) + '\n')
    return target


def run_ffmpeg(source: Path, output: Path, ass: Path, narration: Path | None = None):
    ffmpeg = require_command('ffmpeg')
    # The subtitle path is a local program-generated path, never document content.
    escaped = str(ass).replace('\\', '\\\\').replace(':', '\\:').replace("'", "\\'")
    command = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(source)]
    if narration:
        command.extend(['-i', str(narration), '-map', '0:v:0', '-map', '1:a:0', '-c:a', 'aac', '-b:a', '128k'])
    else:
        command.append('-an')
    command.extend(['-vf', f"subtitles=filename='{escaped}'", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output)])
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError('Video encoding failed: ' + result.stderr[-1200:])


def write_captions(chapters: list[Chapter], directory: Path):
    lines = ['WEBVTT', '']
    ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1440', 'PlayResY: 900', '', '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding', 'Style: Default,DejaVu Sans,24,&H00FFFFFF,&H00FFFFFF,&H80000000,&H80000000,0,0,0,0,100,100,0,0,3,9,0,2,45,45,25,1', '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    for i, chapter in enumerate(chapters, 1):
        if chapter.end <= chapter.start:
            continue
        lines.extend([str(i), f'{timestamp(chapter.start)} --> {timestamp(chapter.end)}', html.escape(chapter.caption), ''])
        text = chapter.caption.replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')
        ass.append(f'Dialogue: 0,{timestamp(chapter.start, ass=True)},{timestamp(chapter.end, ass=True)},Default,,0,0,0,,{text}')
    (directory / 'walkthrough.vtt').write_text('\n'.join(lines), encoding='utf8')
    (directory / 'walkthrough.ass').write_text('\n'.join(ass)+'\n', encoding='utf8')


def render_recording(source: Path, chapters: list[Chapter], output: Path, narration_mode: str, voice: str):
    write_captions(chapters, output)
    narration = synthesize_narration(chapters, output, voice, media_duration(source)) if narration_mode == 'flite' else None
    if narration:
        segments = json.loads((output / 'narration.json').read_text())['segments']
        cues = []
        for chapter in chapters:
            spoken = next((segment for segment in segments if segment['chapter'] == chapter.name and abs(segment['start'] - chapter.start - 0.2) < 0.15), None)
            end = min(chapter.end, spoken['end'] + 0.7) if spoken else chapter.end
            cues.append(Chapter(chapter.name, chapter.start, chapter.caption, end))
        write_captions(cues, output)
    run_ffmpeg(source, output / 'walkthrough.mp4', output / 'walkthrough.ass', narration)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url')
    parser.add_argument('--sample-zip', type=Path)
    parser.add_argument('--storage-state', type=Path, help='Private Playwright state from an authenticated normal Hyfin/owner login; keep outside Git.')
    parser.add_argument('--output-dir', type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument('--render-existing', action='store_true', help='Render an existing actual recording and timeline without browser, authentication or model calls.')
    parser.add_argument('--narration', choices=['none', 'flite'], default='none', help='Optional offline speech from the actual timed captions.')
    parser.add_argument('--voice', choices=['awb', 'kal', 'kal16', 'rms', 'slt'], default='slt')
    parser.add_argument('--authorize-recording', action='store_true')
    parser.add_argument('--allow-local', action='store_true', help='Permit a clearly marked local rehearsal, never presented as deployed verification.')
    parser.add_argument('--preflight', action='store_true', help='Only check access/configuration; do not upload, synthesize or match.')
    parser.add_argument('--hold-scale', type=float, default=1.0, help='Use 1 for the final video; shorter holds are only for QA.')
    parser.add_argument('--question-rounds', type=int, default=1)
    parser.add_argument('--expected-documents', type=int, default=11, help='Number of extracted source documents required before any model action.')
    args = parser.parse_args()
    args.output_dir = args.output_dir.resolve()
    if args.render_existing:
        timeline = json.loads((args.output_dir / 'timeline.json').read_text())
        if timeline.get('recording_kind') != 'actual-browser-workflow':
            raise RuntimeError('The existing timeline is not an actual workflow recorded by this script.')
        source = (args.output_dir / timeline['raw_video']).resolve()
        if not source.is_relative_to(args.output_dir) or not source.is_file():
            raise RuntimeError('The actual raw recording is unavailable inside the output directory.')
        chapters = [Chapter(**chapter) for chapter in timeline['chapters']]
        render_recording(source, chapters, args.output_dir, args.narration, args.voice)
        verification_path = args.output_dir / 'verification.json'
        if verification_path.exists():
            verification = json.loads(verification_path.read_text())
            verification['narration'] = {'engine': 'ffmpeg-flite', 'voice': args.voice, 'offline': True} if args.narration == 'flite' else None
            verification['duration_seconds'] = media_duration(args.output_dir / 'walkthrough.mp4')
            verification_path.write_text(json.dumps(verification, indent=2) + '\n')
        print('Rendered the existing actual recording locally. No browser, authentication or model call was made.')
        return
    if not args.base_url or not args.sample_zip:
        parser.error('--base-url and --sample-zip are required for preflight or recording.')
    if not args.preflight and not args.authorize_recording:
        parser.error('Recording model-backed work requires --authorize-recording after root gives the go-ahead.')
    origin_parts = urlsplit(args.base_url)
    origin = request_origin(args.base_url)
    local = origin_parts.hostname in ['localhost', '127.0.0.1', '::1']
    if origin_parts.scheme != 'https' and not (local and args.allow_local):
        parser.error('Use the HTTPS internal app, or --allow-local for a labelled rehearsal.')
    if not local and not args.storage_state:
        parser.error('The deployed email gate requires --storage-state from an authenticated normal Hyfin/owner login. Access service headers alone are unsupported.')
    storage_state = None
    if args.storage_state:
        if args.storage_state.resolve().is_relative_to(ROOT.resolve()):
            parser.error('Keep the private browser-state file outside the Git repository.')
        try:
            storage_state = filter_storage_state(json.loads(args.storage_state.read_text()), origin)
        except (OSError, ValueError, TypeError):
            raise RuntimeError('Unable to read the private browser-state file; export a valid authenticated Playwright state outside Git.') from None
    if not args.sample_zip.is_file():
        parser.error('The sample archive is not available at the supplied path.')
    if not 0 < args.hold_scale <= 2:
        parser.error('--hold-scale must be greater than 0 and no more than 2.')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    import os
    access_id, access_secret = os.getenv('CF_ACCESS_CLIENT_ID'), os.getenv('CF_ACCESS_CLIENT_SECRET')
    if storage_state is not None:
        # Service authentication can replace the email-bearing Access identity.
        # The current backend requires a normal user's signed email claim.
        access_id = access_secret = None
    if bool(access_id) != bool(access_secret):
        raise RuntimeError('Both Access service credential environment variables are required.')
    proxy_options = None
    proxy_url = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
    if proxy_url:
        proxy_parts = urlsplit(proxy_url)
        proxy_host = proxy_parts.hostname or ''
        if ':' in proxy_host:
            proxy_host = '[' + proxy_host + ']'
        proxy_options = {'server': proxy_parts.scheme + '://' + proxy_host + (':' + str(proxy_parts.port) if proxy_parts.port else '')}
        if proxy_parts.username:
            from urllib.parse import unquote
            proxy_options['username'] = unquote(proxy_parts.username)
            proxy_options['password'] = unquote(proxy_parts.password or '')
    require_command('ffmpeg'); require_command('ffprobe')
    chromium = require_command('chromium')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chromium, headless=True, args=['--no-sandbox'])
        context = browser.new_context(viewport={'width': 1440, 'height': 900}, record_video_dir=str(args.output_dir / 'raw'), record_video_size={'width': 1440, 'height': 900}, reduced_motion='reduce', storage_state=storage_state, proxy=proxy_options, user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36')
        if access_id and access_secret:
            def authenticate_route(route):
                headers = access_headers(route.request.url, route.request.headers, origin, access_id, access_secret)
                try:
                    if request_origin(route.request.url) == origin:
                        response = route.fetch(headers=headers, max_redirects=0, timeout=180_000)
                        route.fulfill(response=response)
                    else:
                        route.continue_(headers=headers)
                except Exception:
                    # Never let an event-handler exception print request headers.
                    try:
                        route.abort('failed')
                    except Exception:
                        pass
            context.route('**/*', authenticate_route)
        page = context.new_page()
        tracker = Walkthrough(page, args.output_dir, args.hold_scale)
        page.on('pageerror', lambda error: tracker.console_errors.append(type(error).__name__))
        page.on('response', tracker.observe_response)
        page.goto(args.base_url, wait_until='networkidle', timeout=120_000)
        if request_origin(page.url) != origin:
            raise RuntimeError('The app redirected to login. Refresh the private browser state from a normal Hyfin/owner login; service headers alone cannot pass the email gate. No OTP will be requested by this script.')
        headers = {'CF-Access-Client-Id': access_id, 'CF-Access-Client-Secret': access_secret} if access_id else {}
        response = context.request.get(origin + '/api/workspace/config', headers=headers, timeout=120_000, max_redirects=0)
        if args.preflight:
            page.screenshot(path=str(args.output_dir / 'preflight.png'), full_page=False)
            (args.output_dir / 'preflight-status.json').write_text(json.dumps({'http_status': response.status, 'same_origin': request_origin(page.url) == origin}, indent=2) + '\n')
        if response.status != 200:
            raise RuntimeError(f'Workspace configuration is unavailable (HTTP {response.status}). The current gate requires an authenticated normal Hyfin/owner session with a signed email claim; refresh the private browser state. Service headers alone are unsupported.')
        config = response.json()
        if not config.get('llm_configured') or not config.get('knowledge_configured'):
            raise RuntimeError('The intake model or live knowledge connection is not configured; refusing to record a substitute workflow.')
        if args.preflight:
            (args.output_dir / 'preflight-status.json').write_text(json.dumps({'http_status': response.status, 'same_origin': True, 'llm_configured': config.get('llm_configured') is True, 'knowledge_configured': config.get('knowledge_configured') is True}, indent=2) + '\n')
            print('Preflight passed: authenticated internal app, intake model and live knowledge configured.')
            browser.close()
            return
        try:
            tracker.run(args.sample_zip, max_question_rounds=args.question_rounds, expected_documents=args.expected_documents)
        except Exception:
            page.screenshot(path=str(args.output_dir / 'failure.png'), full_page=False)
            context.close(); browser.close()
            raise
        video = page.video
        context.close()
        browser.close()
        source = Path(video.path()) if video else None
        if not source or not source.is_file():
            raise RuntimeError('No browser video was produced.')
    (args.output_dir / 'timeline.json').write_text(json.dumps({'recording_kind': 'actual-browser-workflow', 'raw_video': str(source.resolve().relative_to(args.output_dir)), 'chapters': [asdict(x) for x in tracker.chapters], 'analyst_answers': tracker.answers}, indent=2)+'\n')
    transcript = '\n\n'.join(f'{timestamp(c.start)} {c.name}\n{c.caption}' for c in tracker.chapters)
    transcript += '\n\nActual analyst clarification answers\n' + '\n'.join(f"- {a['path']}: {a['answer']}" for a in tracker.answers)
    (args.output_dir / 'transcript.txt').write_text(transcript+'\n')
    render_recording(source, tracker.chapters, args.output_dir, args.narration, args.voice)
    try:
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    except subprocess.CalledProcessError:
        revision = None
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(args.output_dir / 'walkthrough.mp4')], text=True))
    verification = {'base_origin': origin, 'environment': 'local-rehearsal' if local else 'deployed', 'git_revision': revision, 'actual_providers': tracker.provider_names, 'readiness': {'llm_configured': True, 'knowledge_configured': True}, 'browser_error_count': len(tracker.console_errors), 'duration_seconds': float(probe['format']['duration']), 'video': 'walkthrough.mp4', 'caption_file': 'walkthrough.vtt', 'auth_headers_recorded': False}
    verification['narration'] = {'engine': 'ffmpeg-flite', 'voice': args.voice, 'offline': True} if args.narration == 'flite' else None
    llm_description = config.get('llm') or {}
    verification['intake_model'] = {key: llm_description.get(key) for key in ['provider', 'model']}
    (args.output_dir / 'verification.json').write_text(json.dumps(verification, indent=2)+'\n')
    if tracker.console_errors:
        raise RuntimeError('Video created, but browser errors were observed. Review before publishing.')
    print(f"Created {args.output_dir / 'walkthrough.mp4'} ({verification['duration_seconds']:.1f}s). Review the artifact before publishing.")


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(f'Walkthrough stopped ({type(error).__name__}). Review the private screenshot and safe stage/status files.', file=sys.stderr)
        raise SystemExit(1)

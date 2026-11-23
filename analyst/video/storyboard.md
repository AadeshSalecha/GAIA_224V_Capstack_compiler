# Analyst walkthrough storyboard

Target: approximately four to seven minutes, depending on actual extraction and model latency. Capture the real app at 1440×900. Retain truthful progress states; if editing long waits later, label the shortened sections. Use captions throughout. Do not record a mock response, hardcode ranked providers, or conceal an unconfigured live-data connection.

| Chapter | What the viewer sees | What the explanation establishes |
|---|---|---|
| 1. Internal workspace | Authenticated landing screen, calm upload area, opportunity navigation | This is the internal analyst workflow; the public course demo remains separate. |
| 2. The data room | Upload the XSolar ZIP; document list and extraction notices | PDF, Word and spreadsheets are source evidence. Images/OCR and unsupported content are labelled honestly. Embedded text is not executed as instructions. |
| 3. Synthesis and questions | Actual LLM synthesis; short summary; at most three questions at once | Document evidence and analyst decisions remain distinct. Clarifications address the financing structure rather than filling gaps silently. |
| 4. Review the intake | Source-linked fields, an amount citation, unresolved terms and confirmed financing scope | An analyst reviews the typed inputs before matching. USD reporting units are not automatically a loan-denomination commitment; a customer contract term is not a debt tenor. |
| 5. Live matching | Confirmed intake, job stages, timestamp/version of the live knowledge snapshot | SQL and Z3 use the approved intake and current read-only Supabase knowledge. No model invents eligibility facts. |
| 6. First provider | First real ranked result, overview, exact source excerpts, assumptions | The viewer can read what supports the candidate, the date/confidence, and what is still missing. |
| 7. Second provider | A second actual returned provider, assumptions and pivotal conditions, optional full trace | Ranking is a starting point for diligence; differences and remaining questions are inspectable. |
| 8. Close | Intake/version context and saved opportunity | The team can revisit the source-backed decision and refine the financing scope without overwriting earlier inputs. |

## Verified sample facts to use

The investment summary is dated June2026 and describes a Vietnamese commercial rooftop solar platform. Its total capital need is approximately US$19M over the next18months across debt and equity, with the split open to structuring. The near-term priority is an early debt draw of up to approximately US$3M. A US$1.6M seed equity round is described as already raised. These are distinct figures and must not be merged into one tranche.

Use the source passages on the first page for geography/asset type and page3 for the financing ask. Do not dwell on the final page's personal/contact section. The wider room includes portfolio and financial-model spreadsheets, whose relevant cells should cite sheet/row locations rather than guessed PDF page numbers.

## Analyst answer policy for this recording

1. If asked whether to screen the total raise or the immediate facility: select the near-term debt draw up to US$3M, while retaining the widerUS$19M need as background. This is an analyst screening scope, not a new management statement.
2. If asked senior versus subordinated debt: the source states debt only. Use the broad debt instrument or leave seniority unresolved.
3. If asked about a loan tenor or mandatory loan denomination: retain unknown. The summary's reporting-unit statement and customer contract terms do not settle these financing terms.
4. If asked to split the totalUS$19M into debt and equity: retain unknown; the source expressly says the amounts are open.
5. Any later deliberate hypothetical assumption must be labelled as such on-screen and in the transcript. Never present it as document-supported.

Select providers from the actual results. Prefer the first two distinct institutions returned by the confirmed intake, unless the deployment owner chooses another real returned institution to illustrate a particular trace. Record their actual names in the verification metadata, and write the final transcript after seeing their actual evidence rather than predicting their mandates in this storyboard.

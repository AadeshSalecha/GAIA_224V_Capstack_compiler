"""The automatic compatibility path must never upgrade a shared database."""
from types import SimpleNamespace

import pytest

from capstack.local_upgrade import _local_host, require_local


@pytest.mark.parametrize("host",["","/var/run/postgresql","localhost","127.0.0.1","::1"])
def test_local_addresses_are_allowed(host):
    assert _local_host(host)


@pytest.mark.parametrize("host",["db.project.supabase.co","remote.example","172.17.0.2","localhost,remote.example","127.0.0.1,127.0.0.2"])
def test_remote_and_multihost_addresses_are_refused(host):
    assert not _local_host(host)


class Connection:
    def __init__(self,parameters,database="gaia224v",hosted=False):
        self.info = SimpleNamespace(get_parameters=lambda:parameters)
        self.result = database,hosted
        self.queries = []

    def execute(self,query):
        self.queries.append(query)
        assert query.lstrip().startswith("select")
        return SimpleNamespace(fetchone=lambda:self.result)


@pytest.mark.parametrize("parameters",[
    {"host":"db.project.supabase.co","hostaddr":"127.0.0.1"},
    {"host":"127.0.0.1","hostaddr":"192.0.2.1"},
])
def test_hostaddr_cannot_bypass_remote_target_rejection(parameters):
    conn = Connection(parameters)
    with pytest.raises(ValueError,match="remote and Supabase"):
        require_local(conn)
    assert conn.queries == []


@pytest.mark.parametrize("database,hosted",[("postgres",False),("gaia224v",True)])
def test_local_tunnel_to_a_shared_project_is_refused(database,hosted):
    conn = Connection({"host":"127.0.0.1"},database,hosted)
    with pytest.raises(ValueError,match="shared or hosted"):
        require_local(conn)


def test_regular_local_database_passes_the_read_only_preflight():
    require_local(Connection({"host":"127.0.0.1"}))

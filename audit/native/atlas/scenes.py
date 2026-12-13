"""Compare existing authored plays to the parent in separate Python processes."""
import importlib.abc
import importlib.util
import json
import subprocess
import sys

PARENT = 'de1386f3b6b2441f8ae251cfc6ec2ae05d1ed91c'


class Parent(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path=None, target=None):
        if fullname in ('native.rulebook.formation', 'native.rulebook.plays', 'native.rulebook.port',
                        'native.ladder', 'native.run', 'native.oracle.snapshot', 'audit.native.lab43.run'):
            return importlib.util.spec_from_loader(fullname, self)

    def exec_module(self, module):
        path = module.__name__.replace('.', '/')+'.py'
        source = subprocess.check_output(['git','show',PARENT+':'+path])
        module.__file__ = path
        exec(compile(source,path,'exec'), module.__dict__)


if __name__ == '__main__':
    if '--parent' in sys.argv:
        sys.meta_path.insert(0, Parent())
    from audit.native.lab43.run import run
    from audit.native.soak.run import CONTACT_SWITCHES

    for n, play in enumerate(('FREE','VERT','BLOCK','LANE_IS','LANE_OS','LANE_IW','LANE_OW','QUICK','JET')):
        for mirror in 'NM':
            defence = ('FREE','MAN','BASE_ZONE','ZONE_DROP')[n%4] if play!='JET' else 'MAN'
            scenario = 'R-opp10' if play=='JET' else 'R-50'
            row = run(scenario,play,defence,mirror,1,switches=CONTACT_SWITCHES)
            del row['cpu_s']
            print(json.dumps(row,sort_keys=True),flush=True)

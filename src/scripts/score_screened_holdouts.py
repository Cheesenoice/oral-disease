from stage_frozen_holdouts import *
def filtered(name):
 blocked={r['file'] for r in csv.DictReader(open(out/(name+'_flags.csv')))}
 if not blocked:return
 dest=name+'_screen'
 for i in sorted((root/name/'images').glob('*')):
  if i.name not in blocked:stage(dest,i.name,i.read_bytes(),(root/name/'labels'/(i.stem+'.txt')).read_bytes())
 assert len(list((root/dest/'images').glob('*')))==len(list((root/name/'images').glob('*')))-len(blocked)
 if any(p.stat().st_size for p in (root/dest/'labels').glob('*')):evaluate(name.split('_')[0],dest)
if __name__=='__main__':
 for n in sys.argv[1:]:filtered(n)

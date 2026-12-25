import subprocess,os,shutil,glob,csv,zipfile,sys
sys.path.insert(0,'/home/claude/kit/src'); from boards import *
O='/home/claude/kit/out/Mini-Lab-Console-kit'; shutil.rmtree(O,ignore_errors=True)
W='/home/claude/kit/work/'
for d in ('gerbers','kicad','parts-lists','firmware'): os.makedirs(f'{O}/{d}')
FRIENDLY={'R':'Resistor 1/4 W','C':'Ceramic capacitor','CP':'Electrolytic capacitor','CP8':'Electrolytic capacitor','LED':'','J2':'Pin header 1x2','J3':'Pin header 1x3','J4':'Pin header 1x4','TP':'Test loop, Keystone 5005 or similar'}
for c in [M]+B:
    k=c.key; n=f'{c.num:02d}-{k}'; g=f'/tmp/g/{n}'; shutil.rmtree(g,ignore_errors=True); os.makedirs(g)
    L='F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts'+(',In1.Cu,In2.Cu' if c.num==0 else '')
    r=subprocess.run(['kicad-cli','pcb','export','gerbers','-o',g+'/','-l',L,'--subtract-soldermask',W+k+'.kicad_pcb'],capture_output=True,text=True); assert r.returncode==0,r.stderr
    r=subprocess.run(['kicad-cli','pcb','export','drill','-o',g+'/','--format','excellon','--excellon-separate-th',W+k+'.kicad_pcb'],capture_output=True,text=True); assert r.returncode==0,r.stderr
    with zipfile.ZipFile(f'{O}/gerbers/{n}.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(glob.glob(g+'/*')): 
            if not f.endswith('.gbrjob'): z.write(f,os.path.basename(f))
    shutil.copy(W+k+'.kicad_pcb',f'{O}/kicad/{n}.kicad_pcb')
    print(n,len(os.listdir(g)))
shutil.copy('/home/claude/kit/fw/code.py',O+'/firmware/')

shutil.copytree('/home/claude/kit/alum',O+'/aluminum-parts')

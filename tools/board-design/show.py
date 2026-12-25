import sys,subprocess
for k in sys.argv[1:]:
    p=f'/home/claude/kit/work/{k}'
    for side,l in (('F','F.Cu,F.Mask,F.SilkS,Edge.Cuts'),('B','B.Cu,F.Cu,B.SilkS,Edge.Cuts')):
        subprocess.run(['kicad-cli','pcb','export','svg','--mode-single'][:4]+['-o',f'{p}-{side}.svg','-l',l,'--page-size-mode','2','--exclude-drawing-sheet',p+'.kicad_pcb'],capture_output=True)
        subprocess.run(['rsvg-convert','-w','1500','-b','white','-o',f'{p}-{side}.png',f'{p}-{side}.svg']) 

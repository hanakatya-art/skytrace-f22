from pathlib import Path
import os
W=Path(__file__).resolve().parent
os.environ['VIEWS']=''
exec(compile((W/'build.py').read_text(),str(W/'build.py'),'exec'),globals())
def ns(view,where,look,lens):
 if not os.getenv('STUDIES') or view in os.getenv('STUDIES').split():
  shoot(view,where,look,lens)
pose()
ns('teeth',(-.446,-6.548,11.626),(0.,-6.548,0.),61.)
ns('topaft',(0,-6.795,10.),(.0,-6.795,0.),68)
ns('claw',(-4.362,-10.674,5.899),(0,-6.662,.113),53.)
ns('quarter',(-8.159,-14.593,5.869),(0,-6.392,.12),71.)
ns('oblique',(-3.01,-14.6,.66),(0,-6.721,.03),55)
ns('runway',(-4.818,-23.045,1.253),(0.0,-2.733,.62),54)
ns('straight',(0,-15.785,-.095),(0,-6.895,-.095),60)
ns('hi',(5.8,-14.45,4.1),(0,-6.354,-.09),51)
ns('aftside',(11.41,-8.805,.754),(0,-6.663,.13),67)
ns('flight',(14.,-25.,8.7),(0.,.0,.423),54)
ns('low',(-2.862,-13.34,-2.36),(0,-6.132,-.066),41)
pose(0.,1.,1.,0.,0.,.35)
ns('ground',(-4.9,-20,1.316),(.25,-5.85,-.38),54)
pose()
for side0 in 'LR':
 set_angle("NozzleTop"+side0,x=25.); set_angle("NozzleBase"+side0,x=-25.)
ns("slope",(-4.877,-11.337,-1.388),(0,-6.956,-.263),51.)
for side0 in 'LR':
 set_angle("NozzleTop"+side0,x=56.); set_angle("NozzleBase"+side0,x=-56.)
ns('open',(0,-15.732,-.102),(0,-6.995,-.104),56)
ns('openhigh',(4.3,-14.921,3.61),(0,-6.513,-.105),59)
ns('lowopen',(-5.2,-11.14,-3.2),(0,-6.784,-.443),45)
ns('edgeopen',(3.167,-12.711,-.436),(.91,-6.89,-.389),74)
ns('edgeunder',(3.972,-9.811,-2.03),(.91,-6.617,-.246),56)

shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled;
#include "res://terrain/air.gdshaderinc"
#include "res://terrain/shadow.gdshaderinc"
uniform sampler2D detail : filter_linear_mipmap,repeat_enable;
uniform sampler2D apron : filter_linear_mipmap,repeat_disable;
uniform bool instanced=false;
uniform sampler2D streets : filter_linear_mipmap, repeat_disable;
varying vec3 wp;
varying vec3 norm;
varying vec3 dims;
varying vec3 local;
varying vec4 col;
varying vec2 tag;
float hash(vec2 q) {
 vec3 p=fract(vec3(q.xyx)*vec3(.01361,.01377,.01529));
 p+=dot(p,p.zyx+19.19);
 return fract((p.x+p.y)*p.z);
}
vec3 card(float num,vec2 uv){
  vec2 at=vec2(mod(num,4.),floor(num*.25));
  return texture(apron,(at+clamp(uv,.003,.997))*.25).rgb;
}
float line_aa(float a, float b, float s){return 1.-smoothstep(a-s,a+s,b);}
vec3 strip(vec2 uv,vec3 c,vec4 n) {
 vec2 p=vec2(64.,3430.)*vec2(uv.x-.5,min(uv.y,1.-uv.y));
 if(uv.y<.5) p.x=-p.x;
 float w=min(1.1,.25+length(fwidth(wp))*.467);
 vec3 tarmac=c*(.996+(n.g-.49)*.283+(n.a-.5)*.32);
 float x=abs(p.x);
 float z=p.y;
 float dashes=min(z,3430.-z);
 // runway concrete subdivisions & repaired surface
 float joint=step(.982,fract((p.x+32.)/8.))+step(.985,fract(z/11.));
 tarmac*=1.-.137*joint*(1.-smoothstep(.85,2.6,w));
 float wear=smoothstep(1.2,4.,x)*(1.-smoothstep(6.,12.,x))*(1.-smoothstep(216.,1088.,z));
 float wear_pattern=texture(detail,p*vec2(.088,.0014)).r;
 tarmac*=1.-smoothstep(116.,393.,z)*wear*(.32+.44*wear_pattern);
 float paint=0.;
 if(z<86. && z>26. && x<28. && x>2.)paint=max(paint,line_aa(1.39,abs(mod(x-2.,4.4)-2.2),w));
 if(z>=104. && z<=142. && x<11.8){
  vec3 numeral=card(uv.y>.5?0.:1.,vec2(p.x/23.6+.5,1.-(z-104.)/38.));
  paint=max(paint,unit((numeral.r-.264)*1.59));
 }
 paint=max(paint,line_aa(.77,abs(x-30.1),w));
 if(z>160. && mod(z,56.)<31.)paint=max(paint,line_aa(.73,x,w));
 if(z>361. && z<414.)paint=max(paint,line_aa(4.45,abs(x-14.3),w));
 if(z>185. && z<954. && mod(z-185.,148.)<29. && x>10. && x<24. && abs(z-385.)>58.){
  float k=floor((z-185.)/296.);
  if(x<23.-4.35*k)paint=max(paint,line_aa(1.29,abs(mod(x-10.,4.42)-2.21),w));
 }
 if(z<3.)paint=max(paint,1.);
 return mix(tarmac,vec3(.922,.933,.904)*(1.-.327*wear),paint*(.901+.099*n.g));
}
void vertex(){
 wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
 norm=normalize(mat3(MODEL_MATRIX)*NORMAL);
 dims=vec3(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz),length(MODEL_MATRIX[2].xyz));
 tag=instanced?INSTANCE_CUSTOM.rg:UV2;
 local=VERTEX;
 col=COLOR;
}
void fragment(){
 int kind=int(tag.x+.5);
 vec3 eye=CAMERA_POSITION_WORLD;
 vec3 viewray=normalize(wp-eye);
 float dist=length(wp-eye);
 vec3 nor=normalize(norm);
 if(dot(nor,viewray)>0.)nor=-nor;
 vec3 c=col.rgb;
 float id=tag.y;
 vec3 outc;
 vec2 side=abs(nor.x)>.65?wp.zy:wp.xy;
 vec2 t=abs(nor.y)>.65?wp.xz:side;
 vec4 grain=texture(detail,t/184.);
 vec3 lit=lighting(nor);
 if(kind==14){
  outc=c*lit;
  if(local.y>0.04)outc=vec3(.094,.132,.167)+lit*.121;
  if(abs(local.z)>.49 && abs(local.x)>.182 && abs(local.y+.13)<.19)outc=(local.z<0.?vec3(1.,.916,.711):vec3(.98,.152,.074))*(.482+lights_on*1.23);
 }else if(kind==13){
  vec3 paving=strip(UV,c,grain);
  outc=lighting(vec3(0.,1.,0.))*paving;
 } else if(kind==5){
  outc=card(id,UV)*max(vec3(.536),lit);
 } else if(kind==10 || kind==11 || kind==12){
  // architectural curtain walls, core lighting and roof ballast
  vec3 p=local*dims;
  vec2 q=abs(nor.x)>.62 ? vec2(p.z,p.y):vec2(p.x,p.y);
  if(abs(nor.y)>.52){
   vec3 roof=mix(c,vec3(.46,.489,.498),.51);
   float rim=smoothstep(.416,.48,max(abs(local.x),abs(local.z)));
   roof=mix(roof*.89,roof*1.13,rim);
   float hvac=smoothstep(.147,.167,min(abs(local.x),abs(local.z)))*(1.-smoothstep(.251,.267,max(abs(local.x),abs(local.z))));
   float lines=(1.-smoothstep(.009,.025,abs(fract(p.x*.206)*.5-.25)))*(1.-rim);
   roof*=1.+hvac*.24-lines*.19;
   roof*=.91+.12*hash(vec2(id,floor(p.y*.34)));
   outc=roof*lit*(.932+grain.g*.143);
  }else{
   q.y+=dims.y*.5;
   float bh=unit(q.y/dims.y);
   float tall=step(74.,dims.y);
   float glass_tower=step(.495,fract(id*.615));
   if(kind==11)glass_tower=1.;
   float parts=mix(4.21,2.11,glass_tower);
   vec2 cell=q/vec2(parts,3.67);
   vec2 uv=fract(cell);
   float hashnum=hash(floor(cell)+vec2(id,id*.447));
   float pane=line_aa(mix(.293,.465,glass_tower),abs(uv.x-.5),.044)*line_aa(mix(.272,.394,glass_tower),abs(uv.y-.49),.029);
   if(kind==12)pane=line_aa(.284,abs(uv.y-.5),.034);
   float filter_factor=smoothstep(.252,1.031,max(fwidth(cell.x),fwidth(cell.y)));
   pane=mix(pane,mix(.34,.726,glass_tower),filter_factor);
   float shadow=.578+.422*smoothstep(.0,.746,bh);
   vec3 reflect_ray=reflect(viewray,nor);
   float randstrip=hash(vec2(floor(cell.x),id));
   vec3 reflected=high_sky(reflect_ray);
   float albedo=.61+.27*hash(vec2(id,id*.311));
   float face=.38+.47*unit(dot(nor,sun_dir));
   vec3 glass=mix(c*lit*.51,reflected*(.096+bh*.828),.39+glass_tower*.21)*albedo;
   glass+=vec3(.023,.061,.091)*light_level*bh;
   float sun_spot=pow(unit(dot(reflect_ray,sun_dir)),28.);
   glass+=sunlight*sun_spot*.79*bh;
   glass*=.892+(hashnum-.53)*.268*(1.-filter_factor)+.158*randstrip;
   vec3 wall=c*lit*(.943+.047*glass_tower);
   float band=line_aa(.226,abs(mod(q.y,7.34)-.264),.113);
   float strip1=step(.746,hash(vec2(id+4.65,id*.277)));
   wall*=1.-.261*band*(1.-filter_factor)*strip1;
   float core=line_aa(2.55,abs(q.x),.26);
   pane*=1.-core*strip1*.503;
   wall+=vec3(.121,.096,.052)*core*strip1*light_level;
   float pin=line_aa(.105,abs(mod(q.x+id*13.,15.)-7.5),.11);
   if(glass_tower>.5 && dist<4300.)pane*=1.-pin*.884;
   float winlit=step(.671,hashnum+sin(floor(cell.y)*.191+id)*.126);
   if(glass_tower>.45)winlit*=step(.38,hash(vec2(floor(cell.y),id)));
   vec3 beam=mix(vec3(1.,.788,.425),vec3(.758,.951,1.),step(.791,randstrip));
   outc=mix(wall,glass,pane)*shadow;
   float l=mix(winlit,.267,filter_factor)*(.753+.621*hashnum);
   l*=.36+.694*hash(vec2(id*4.9,id*.135))+.109*abs(sin(q.y*.616+id));
   outc+=lights_on*beam*pane*l*1.49;
   outc+=smoothstep(.969,.981,bh)*tall*lights_on*glass_tower*vec3(.156,.427,.571);
  }
 }else if(kind==2){
  outc=mix(c*lit,high_sky(reflect(viewray,nor)),.275)+vec3(.853,.771,.571)*lights_on*.56;
 }else if(kind==3 || kind==4){
  outc=c*max(lit,vec3(kind==3?.923:1.26));
 }else if(kind==6){
  // road with edge lines, division strips and bicycle shoulder
  float x=abs(UV.x-.5);
  float y=fract(UV.y);
  float dash=step(.49,y)*line_aa(.008,abs(x-.238),.007);
  float spine=line_aa(.008,x,.004);
  float solid=line_aa(.011,abs(x-.451),.006);
  vec3 surf=mix(c*(.958+grain.r*.112),vec3(.786),max(dash,solid)*.8);
  outc=mix(surf,vec3(.977,.746,.245),spine)*lit;
 }else if(kind==7){
  float v=fract(UV.y);
  outc=vec3(.529,.73,.792)*(.68+grain.a*.372+.09*sin(v*62.+TIME*.6))*lit;
 }else if(kind==9){
  float rib=sin((abs(nor.x)>.7?t.x:t.y)*3.637);
  outc=c*lit*(.91+grain.r*.129+rib*.068*(1.-smoothstep(258.,1442.,dist)));
 }else if(kind==8){
  outc=c*lit*(.83+.254*grain.r);
 }else{
  outc=c*lit*(.919+.113*grain.b);
 }
 vec2 st_uv=(wp.xz+vec2(10240.,7168.))/16384.;
 if(wp.y<22. && st_uv.x>0. && st_uv.y>0. && st_uv.x<1. && st_uv.y<1.){
  vec3 shadow=texture(streets,st_uv).rgb;
  outc*=1.-shadow.r*.414*light_level-shadow.g*.173-shadow.b*.059;
 }
 ALBEDO=cover(wp)*distance_fog(outc,wp,eye);
}

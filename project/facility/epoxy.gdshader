shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D aggregate: filter_linear_mipmap,repeat_enable;
uniform float hoist=1.882;
varying vec2 plane;
void vertex(){
 plane=VERTEX.xz;
}
float linex(float x,float half_w,float feather){
 return 1.-smoothstep(half_w,half_w+feather,abs(x));
}
void fragment(){
 vec2 q=plane;
 float aft=q.y;
 float r=length(q);
 float feather=clamp(fwidth(r),.003,.661);
 vec4 a=texture(aggregate,q*.039);
 vec4 b=texture(aggregate,q*.553);
 vec3 base=vec3(.113,.141,.166)*(.76+(a.b*.26+a.g*.263+b.r*.104));
 float mark=linex(q.x,.023,feather)*step(9.1,abs(aft))*(1.-step(22.,abs(aft)));
 float warn=linex(abs(q.x)-11.2,.028,feather)*.721;
 warn+=linex(abs(aft)-14.28,.051,feather)*step(11.25,abs(q.x));
 float circle=linex(r-11.06,.024,feather)*.529+linex(r-11.27,.042,feather)*.917;
 float ang=atan(q.y,q.x);
 float tick=linex(mod(ang+.01636,.032725)-.01636,.002,feather*.061)*linex(r-10.917,.067,feather);
 float strip=linex(mod(ang+.1309,.26179)-.1309,.002914,feather*.076)*linex(r-10.799,.212,feather);
 circle+=max(tick*.485,strip);
 vec2 wh=abs(mod(q+2.7,5.4)-2.7);
 float seam=linex(min(wh.x,wh.y),.012,feather);
 float edge=linex(min(wh.x,wh.y)-.027,.015,feather);
 float lane=linex(abs(q.x)-18.48,.418,feather);
 float arrows=smoothstep(.29,.38,fract((q.y+abs(q.x))*.75))*lane;
 vec3 white=vec3(.704,.769,.724);
 vec3 amber=vec3(.964,.631,.163);
 float circle2=linex(r-11.64,.047,feather);
 float lamps=step(.9,cos(ang*24.))*circle2;
 float shadow=exp(-dot(q*vec2(.263,.128),q*vec2(.263,.128)))*mix(.841,.262,smoothstep(1.88,13.,hoist));
 shadow+=exp(-dot(q*vec2(.163,.419)-vec2(.0,.84),q*vec2(.163,.419)-vec2(.0,.84)))*mix(.65,.127,smoothstep(1.9,9.,hoist));
 for(int i=0;i<3;i++){
  vec2 p=q-(i==0?vec2(0.,-3.957):vec2(i==1?1.54:-1.54,2.346));
  shadow+=exp(-dot(p,p)*4.11)*(.849*(1.-smoothstep(2.,3.6,hoist)));
 }
 base=mix(base,amber,clamp(warn*.86+arrows*.602+mark*.916,0.,.86));
 base=mix(base,white,clamp(circle*.784,0.,.925));
 base*=1.+edge*.162-seam*.683;
 base*=1.-smoothstep(17.,39.,r)*.76;
 base*=1.-clamp(shadow,.0,.951);
 float pools=exp(-pow((abs(q.x)-16.)*.361,2.))*smoothstep(-.38,1.,cos(q.y*.314));
 vec3 strips=vec3(.833,.946,1.)*(.048+.173*pools)*exp(-pow((abs(q.x)-16.)*.337,2.));
 ALBEDO=base;
 METALLIC=.033;
 ROUGHNESS=.654+.16*b.g-.041*a.a;
 SPECULAR=.064;
 EMISSION=vec3(.149,.834,.77)*lamps+strips;
}

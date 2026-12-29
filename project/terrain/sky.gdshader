shader_type sky;
#include "res://terrain/air.gdshaderinc"
uniform sampler2D grain : repeat_enable,filter_linear_mipmap;
uniform float clock_s = 0.;
float hash3(vec3 p){
 p=fract(p*vec3(.1031,.11369,.13787));
 p+=dot(p,p.yzx+19.19);
 return fract((p.x+p.y)*p.z);
}
void sky(){
 vec3 d=EYEDIR;
 float s=unit(dot(d,sun_dir));
 vec3 skycol=high_sky(d);
 if(d.y>0.) {
  vec2 uv=d.xz/(.01+d.y);
  uv.y+=clock_s*.002;
  vec3 n=texture(grain,uv*vec2(.041,.12)).rgb;
  vec3 m=texture(grain,uv*vec2(.066,.189)-n.rb*.068).rgb;
  float cirrus=smoothstep(.491-.125*weather,.793,(n.r*.35+m.b*.48+n.g*.17));
  skycol=mix(skycol,air_tint+sunlight*vec3(.267,.24,.208),cirrus*(.44+.4*weather)*smoothstep(.014,.152,d.y));
  if(lights_on>.68){
   vec3 star_grid=d*369.;
   float core=length(fract(star_grid)-.5);
   float star=smoothstep(.23,.01,core)*step(.963,hash3(floor(star_grid)));
   skycol+=star*vec3(.641,.71,.769)*smoothstep(.125,.6,d.y);
  }
 }
 skycol+=smoothstep(.999916,.999953,s)*(lights_on>.69?vec3(.471,.512,.588):vec3(.89,.782,.71));
 COLOR=max(vec3(0.),skycol);
}

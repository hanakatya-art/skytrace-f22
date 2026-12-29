shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled;
#include "res://terrain/air.gdshaderinc"
#include "res://terrain/shadow.gdshaderinc"
#include "res://terrain/sample.gdshaderinc"
uniform sampler2D biomes : filter_linear_mipmap,repeat_disable;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform sampler2D streets : filter_linear_mipmap, repeat_disable;
varying vec3 world;
void vertex(){
 vec2 xz=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
 VERTEX.y+=elev(xz);
 world=vec3(xz.x,VERTEX.y,xz.y);
}
void fragment(){
 float dist=length(CAMERA_POSITION_WORLD-world);
 vec3 n=recover_n(land_data(world.xz));
 vec2 slope=world.xz+world.y*vec2(.713,.458);
 vec4 rock0=texture(grain,slope/504.);
 vec4 rock1=texture(grain,(slope.yx-vec2(world.y*.273,0.))/87.);
 vec4 surface=texture(grain,world.xz/23.6);
 vec3 albedo=texture(biomes,.5+world.xz/65536.).rgb;
 float mount=smoothstep(14.,450.,world.y);
 float grit=(rock0.g-.5)*.308+(rock1.g-.5)*.238+(surface.a-.5)*.236;
 float striations=.73*rock0.r+.37*rock1.b-.56;
 float cliffs=smoothstep(.065,.39,1.-n.y+striations*.19);
 float smooth_rock=1.-smoothstep(2100.,2550.,world.y);
 vec3 cliffcolor=vec3(.389,.381,.37)+vec3(grit*.471+striations*.17);
 albedo=mix(albedo,cliffcolor,.46*cliffs*smooth_rock);
 float variation=(rock0.b-.5)*.473+grit*.548+striations*.26;
 albedo*=1.+variation*(.74+cliffs*.461);
 albedo*=1.-.22*(1.-smoothstep(0.,2.,world.y));
 // relief detail affects the local incidence angle
 n=normalize(n+((rock1.gbr+rock0.rbg)-vec3(1.))*(.17+.334*cliffs)*mount);
 vec3 shade=lighting(n);
 shade*=.917+mount*.011;
 vec3 key=albedo*shade;
 key+=vec3(.01,.02,.037)*mount*(1.-unit(dot(n,sun_dir)))*light_level;
 vec2 st_uv=(world.xz+vec2(10240.,7168.))/16384.;
 if(world.y<22. && st_uv.x>0. && st_uv.y>0. && st_uv.x<1. && st_uv.y<1.){
  vec3 shadow=texture(streets,st_uv).rgb;
  key*=1.-shadow.r*.414*light_level-shadow.g*.173-shadow.b*.059;
 }
 ALBEDO=distance_fog(key*cover(world),world,CAMERA_POSITION_WORLD);
}

shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,fog_disabled,shadows_disabled;
#include "res://terrain/air.gdshaderinc"
uniform sampler2D cumulus: filter_linear_mipmap, repeat_disable;
varying vec3 world;
varying float fade;
varying vec2 tex;
void vertex(){
 vec3 origin=MODEL_MATRIX[3].xyz;
 float id=mod(floor(abs(origin.x)),4.);
 vec3 side=normalize(INV_VIEW_MATRIX[0].xyz);
 vec3 up=normalize(INV_VIEW_MATRIX[1].xyz);
 side=normalize(mix(vec3(side.x,0.,side.z),side,.75));
 up=normalize(mix(vec3(0.,1.,0.),up,.72));
 vec3 v=origin+VERTEX.x*side*length(MODEL_MATRIX[0].xyz)+VERTEX.y*up*length(MODEL_MATRIX[1].xyz);
 POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(v,1.);
 tex=UV*.5+vec2(mod(id,2.),floor(id/2.))*.5;
 world=v;fade=smoothstep(280.,2080.,distance(origin,CAMERA_POSITION_WORLD));
}
void fragment(){
 vec4 puff=texture(cumulus,tex);
 vec3 dir=normalize(world-CAMERA_POSITION_WORLD);
 vec3 base=puff.rgb*(ambient_tint*.74+sunlight*.647);
 base+=.186*sunlight*pow(unit(dot(dir,sun_dir)),4.);
 ALBEDO=mix(base,atmo(dir),smoothstep(3200.,28900.,length(world-CAMERA_POSITION_WORLD))*.681);
 ALPHA=puff.a*fade*.96;
}

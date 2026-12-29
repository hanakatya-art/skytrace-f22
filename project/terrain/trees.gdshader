shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
#include "res://terrain/air.gdshaderinc"
uniform sampler2D cover : filter_linear_mipmap, repeat_disable;
varying vec3 world;
varying vec3 pigment;
varying vec2 uv;
varying float fade;
void vertex(){
 vec3 eye=CAMERA_POSITION_WORLD;
 vec3 coord=MODEL_MATRIX[3].xyz;
 float width=length(MODEL_MATRIX[0].xyz);
 float height=length(MODEL_MATRIX[1].xyz);
 vec3 incoming=normalize(eye-coord);
 vec3 right=normalize(cross(vec3(0.,1.,0.),incoming));
 vec3 up=normalize(mix(vec3(0.,1.,0.),cross(incoming,right),.39+.61*smoothstep(.55,1.,incoming.y)));
 world=coord+VERTEX.x*width*right+VERTEX.y*height*up;
 POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(world,1.);
 vec2 at=vec2(mod(INSTANCE_CUSTOM.r,2.),floor(INSTANCE_CUSTOM.r*.5));
 uv=(at+UV)*.5;
 fade=smoothstep(4670.,7081.,distance(coord,eye));
 pigment=COLOR.rgb;
}
void fragment(){
 vec4 p=texture(cover,uv);
 if(p.a<.306+fade*.695)discard;
 vec3 tree=pigment*(.46+p.rgb*.79);
 if(UV.y>.887)tree=vec3(.219,.19,.132);
 ALBEDO=distance_fog(tree*(ambient_tint*.803+sunlight*.461),world,CAMERA_POSITION_WORLD);
}

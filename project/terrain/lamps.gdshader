shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://terrain/air.gdshaderinc"
varying float brightness;
varying vec3 col;
void vertex(){
 vec3 center=MODEL_MATRIX[3].xyz;
 vec3 delta=center-CAMERA_POSITION_WORLD;
 float r=length(delta);
 float scale=INSTANCE_CUSTOM.x;
 float typ=INSTANCE_CUSTOM.y;
 float size=scale*(1.52+.0021*min(r,5700.));
 float fade=1.-smoothstep(3104.,15110.,r);
 float b=typ<.5?lights_on:mix(typ<1.5?.321:.882,1.31,lights_on);
 if(typ>2.5)b*=smoothstep(.34,.96,sin(TIME*3.858+center.z*.031))*.82+.218;
 brightness=fade*b;
 vec3 s=vec3(VERTEX.xy*size,0.);
 vec3 eye=(VIEW_MATRIX*vec4(center,1.)).xyz + s;
 POSITION=PROJECTION_MATRIX*vec4(eye,1.);
 col=COLOR.rgb;
}
void fragment(){
 float r=length(UV*2.-1.);
 float core=1.-smoothstep(.031,.288,r);
 ALBEDO=col;
 ALPHA=brightness*(core+pow(max(1.-r,0.),3.)*.825);
}

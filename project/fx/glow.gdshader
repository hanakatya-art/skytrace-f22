shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
uniform sampler2D atlas : repeat_disable,filter_linear_mipmap;
varying vec2 uv;
varying vec4 tint;
varying float glow;
void vertex(){
 vec3 pos=MODEL_MATRIX[3].xyz;
 vec4 view=VIEW_MATRIX*vec4(pos,1.);
 float sz=INSTANCE_CUSTOM.y;
 float id=INSTANCE_CUSTOM.x;
 float theta=INSTANCE_CUSTOM.z;
 vec2 q=VERTEX.xy*vec2(sz,INSTANCE_CUSTOM.w);
 q=mat2(vec2(cos(theta),sin(theta)),vec2(-sin(theta),cos(theta)))*q;
 view.xy+=q;
 POSITION=PROJECTION_MATRIX*view;
 uv=(clamp(UV,.001,.999)+vec2(mod(id,4.),floor(id/4.)))*.25;
 tint=COLOR;
 tint.a*=smoothstep(.04,min(21.,sz*.873+.23),-view.z);
 glow=step(id,3.5);
}
void fragment(){
 vec4 p=texture(atlas,uv);
 ALBEDO=p.rgb*tint.rgb*(1.+glow*.352);
 ALPHA=p.a*tint.a;
}

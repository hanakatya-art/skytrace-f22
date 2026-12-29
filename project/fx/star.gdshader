shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled,fog_disabled;
uniform vec4 tint : source_color = vec4(1.,.684,.263,1.);
uniform float strength=1.0;
uniform float horizontal=0.0;
uniform float minimum=0.0;
void vertex(){
 float r=distance(MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
 vec2 dim=vec2(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz));
 vec4 center=VIEW_MATRIX*MODEL_MATRIX[3];
 center.xy+=VERTEX.xy*max(dim,vec2(minimum*r));
 POSITION=PROJECTION_MATRIX*center;
}
void fragment(){
 vec2 p=UV*2.-1.;
 float r=length(p);
 float halo=pow(clamp(1.-r,0.,1.),3.)*.372;
 float star=pow(clamp(1.-abs(p.y*7.),0.,1.),5.)*(1.-abs(p.x));
 float core=1.-smoothstep(.0,.233,r);
 ALBEDO=mix(tint.rgb,vec3(1.),core*.52);
 ALPHA=(core+halo+star*horizontal)*strength*tint.a;
}

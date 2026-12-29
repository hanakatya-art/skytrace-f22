uniform sampler2D covermap : filter_linear_mipmap,repeat_enable;
uniform float groundcover=0.;
float cover(vec3 p){
 if(groundcover<=.01) return 1.;
 vec2 uv=(p.xz+vec2(-TIME*8.31,TIME*3.25)+sun_dir.xz/max(.15,sun_dir.y)*(2610.-1260.*weather-p.y))/24250.+vec2(.806,.257);
 vec3 sample0=texture(covermap,uv).rgb;
 float k=mix(sample0.r,sample0.g,step(.5,lights_on));
 return 1.-.265*groundcover*k*(1.-smoothstep(1750.,3500.,p.y));
}

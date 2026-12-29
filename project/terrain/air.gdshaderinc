uniform vec3 sun_dir = vec3(-0.46,0.79,0.39);
uniform vec3 sunlight = vec3(1.015,0.982,0.904);
uniform vec3 ambient_tint = vec3(0.462,0.554,0.655);
uniform vec3 air_tint = vec3(0.724,0.805,0.901);
uniform vec3 zenith = vec3(0.138,0.33,0.594);
uniform float light_level = 1.0;
uniform float lights_on = 0.0;
uniform float haze = 1.0;
uniform float weather = 0.0;
float unit(float x){return clamp(x,0.0,1.0);}
vec3 atmo(vec3 dir){
 float front=pow(unit(dot(dir,sun_dir)*.995),6.);
 return air_tint + sunlight * front*.175;
}
vec3 distance_fog(vec3 c,vec3 world, vec3 camera){
 vec3 dir=world-camera;
 float r=length(dir);
 float depth=max(0.,r-82.);
 float clearAir=exp(-max(0.,camera.y+world.y-1060.)*.000081);
 float f=1.-exp(-depth*(.000052+.000054*weather)*haze*clearAir);
 f=1.-(1.-f)*(1.-smoothstep(21200.,32200.,r));
 return mix(c,atmo(dir/max(.01,r)),unit(f));
}
vec3 lighting(vec3 norm){
 return ambient_tint*(.88+.12*norm.y)+sunlight*max(0.,dot(sun_dir,norm))*.741;
}
vec3 high_sky(vec3 dir) {
 float h=max(0.,dir.y+.002);
 float face=unit(dot(dir,sun_dir));
 float blend=1.-exp(-3.64*h);
 vec3 base=mix(atmo(dir),zenith,blend);
 base=mix(base,base*vec3(.76,.849,.965),smoothstep(.375,1.,h));
 base+=sunlight*(.125*pow(face,12.)+.178*pow(face,145.)+.38*pow(face,831.));
 return base;
}

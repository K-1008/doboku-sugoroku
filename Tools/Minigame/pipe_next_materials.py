"""Look of the NEXT sewer minigame: materials (2026-12-23). Only /Game/MiniGames/PipeCleaner/Next/ is written.

    import pipe_next_materials as M
    M.build()             # create / update every material in place (never delete_all_material_expressions), PIE must be stopped
    M.build("M_SewerWall_Next")

World layout used by the shaders: main pipe along X (0..12605), axis y=0 z=350 r=1250; chambers |x-c|<950 at c=3150/6300/9450;
branches along Y from |y|=1550 (sides +,-,+), axis z=600 r=1000. Floor z=0. Water channel |y|<HW, branch channel |x-c|<BW.
"""
import unreal

NEXT = "/Game/MiniGames/PipeCleaner/Next/"
PBG = "/Game/ProceduralBuildingGenerator/Textures/"
T_BRICK, T_BRICKN = PBG + "Brick/Bricks001_2K_Color", PBG + "Brick/Bricks001_2K_Normal"
T_CONC, T_NOISE = PBG + "Concrete/concrete_floor_02_diff_2k", PBG + "Slum/T_Slums_TilingNOise_M"
T_RUST, T_SOIL = PBG + "Slum/T_Slums_Metal_Rust_03_D", PBG + "Rock/T_Cave_Dirt_D"
T_WATER = "/Engine/Functions/Engine_MaterialFunctions02/ExampleContent/Textures/water_n"
ROB = "/Game/MiniGames/PipeCleaner/Meshes/CleanerRobot/tank_robot_3d_model_"
ME, EAL = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary
CT, MP = unreal.CustomMaterialOutputType, unreal.MaterialProperty
F1, F3 = CT.CMOT_FLOAT1, CT.CMOT_FLOAT3

FOG = """
float3 fogC = float3(0.0120, 0.0275, 0.0300);
float fogD = length(WP - CP);
float fogA = 1.0 - exp(-pow(max(fogD - 1400.0, 0.0) / 6500.0, 1.25));
"""

WALL = FOG + r"""
// ---- which surface: main pipe (cylinder), branch pipe (cylinder), or a flat chamber wall
float cx = 3150.0 + 3150.0 * clamp(floor((WP.x - 1575.0) / 3150.0), 0.0, 2.0);
float dx = WP.x - cx, ay = abs(WP.y);
float3 an = abs(N);
bool cylM = an.x < 0.5 && ay < 1420.0 && abs(dx) > 900.0;
bool cylB = !cylM && an.y < 0.5 && ay > 1620.0;
float2 q; float3 Tu, Tv, Ns;
if (cylM) { float2 r = float2(WP.y, WP.z - 350.0); float2 e = normalize(r); q = float2(WP.x, atan2(r.x, -r.y) * 1250.0);
  Ns = float3(0, -e.x, -e.y); Tu = float3(1, 0, 0); Tv = float3(0, -e.y, e.x); }
else if (cylB) { float2 r = float2(dx, WP.z - 600.0); float2 e = normalize(r); q = float2(WP.y, atan2(r.x, -r.y) * 1000.0);
  Ns = float3(-e.x, 0, -e.y); Tu = float3(0, 1, 0); Tv = float3(-e.y, 0, e.x); }
else if (an.x > an.y && an.x > an.z) { q = float2(WP.y, WP.z); Ns = float3(sign(N.x), 0, 0); Tu = float3(0, 1, 0); Tv = float3(0, 0, 1); }
else if (an.y > an.z) { q = float2(WP.x, WP.z); Ns = float3(0, sign(N.y), 0); Tu = float3(1, 0, 0); Tv = float3(0, 0, 1); }
else { q = WP.xy; Ns = float3(0, 0, sign(N.z)); Tu = float3(1, 0, 0); Tv = float3(0, 1, 0); }
float h = WP.z;
float2 uv = float2(q.x / 860.0, -q.y / 588.0);
float3 br = Texture2DSample(Brick, BrickSampler, uv).rgb;
float3 bn = UnpackNormalMap(Texture2DSample(BrickN, BrickNSampler, uv)).xyz;
float n1 = Texture2DSample(Noise, NoiseSampler, q / 2700.0 + 0.13).r;          // broad stains
float n2 = Texture2DSample(Noise, NoiseSampler, float2(q.x / 420.0, h / 2600.0)).r;   // vertical run-off streaks
float lum = dot(br, 0.3333);
br = lerp(lum.xxx, br, 1.45);                                                  // warmer, more saturated brick
float3 c = br * Tint * (0.65 + 0.75 * n1);
c = lerp(c, c * float3(0.36, 0.38, 0.34), smoothstep(0.42, 0.75, n2) * 0.75);   // dark drips
c = lerp(c, float3(0.42, 0.38, 0.30) * (0.5 + lum), smoothstep(0.62, 0.85, 1.0 - n2) * smoothstep(0.55, 0.8, n1) * 0.35);  // lime
// ---- lower part: rendered concrete foot, then a wet algae band above it
float edgeN = (n1 - 0.45) * 90.0 + (n2 - 0.45) * 60.0;
float foot = 1.0 - smoothstep(112.0, 122.0, h);
float wet = 1.0 - smoothstep(150.0, 330.0, h + edgeN);
float3 cc = Texture2DSample(Conc, ConcSampler, q / 760.0).rgb * float3(0.62, 0.60, 0.52);
c = lerp(c, lerp(c * 0.45, float3(0.030, 0.050, 0.018), 0.55 * saturate(n1 * 1.4)), wet * 0.85);
c = lerp(c, cc * lerp(0.75, 0.32, saturate(1.0 - h / 90.0)), foot);
c *= lerp(0.55, 1.0, smoothstep(112.0, 135.0, h) + foot);                      // shadow line on top of the foot
c *= lerp(0.40, 1.0, saturate(h / 70.0));                                      // contact shadow at the floor
c *= lerp(0.30, 1.0, smoothstep(1350.0, 640.0, h));                            // the crown stays dark
Nrm = normalize(Ns + (Tu * bn.x - Tv * bn.y) * lerp(1.15, 0.25, max(foot, wet * 0.5)));
Rough = lerp(lerp(0.82, 0.60, n2), 0.30, wet);
// ---- soft pool of light round every wall lamp (x = 500 + 1000 k, z = 770, both sides; branches |y| = 2400 + 1200 k, z = 720)
float lampX = floor(WP.x / 1000.0) * 1000.0 + 500.0;
float hasL = cylM && min(abs(lampX - 3150.0), min(abs(lampX - 6300.0), abs(lampX - 9450.0))) > 960.0 ? 1.0 : 0.0;
float lx = WP.x - lampX, lz = h - 712.0;
if (cylB) { lx = (frac((ay - 2400.0) / 1200.0 + 0.5) - 0.5) * 1200.0; lz = h - 720.0; hasL = 1.0; }
float pd = length(float2(lx, lz * 1.05));
float pool = hasL * (exp(-pd * pd / 32000.0) * 1.1 + exp(-pd * pd / 260000.0) * 0.45);
Emis = c * (Amb.rgb + float3(1.0, 0.60, 0.28) * pool * LampGlow);
Emis = lerp(Emis, fogC, fogA);
return c * (1.0 - fogA);
"""

FLOOR = FOG + r"""
struct FL {
  float cx, sd;
  float chan(float2 p, float HW, float BW) {          // signed distance to the water channel (T shaped at the chambers)
    float a = abs(p.y) - HW;
    float b = max(abs(p.x - cx) - BW, -p.y * sd);
    float k = 150.0, hh = saturate(0.5 + 0.5 * (b - a) / k);
    return lerp(b, a, hh) - k * hh * (1.0 - hh);
  }
};
float2 p = WP.xy; float ay = abs(p.y); float2 gx = ddx(p), gy = ddy(p);
FL f; float ci = clamp(floor((p.x - 1575.0) / 3150.0), 0.0, 2.0);
f.cx = 3150.0 + 3150.0 * ci; f.sd = ci == 1.0 ? -1.0 : 1.0;
float dx = p.x - f.cx;
float3 V = normalize(CP - WP);
float d = f.chan(p, HW, BW);
float2 pw = p - V.xy / max(V.z, 0.12) * 20.0;          // the water lies a little below the floor
float dw = f.chan(pw, HW, BW);
bool inCh = d < 0.0;
bool face = inCh && dw > 0.0;                          // inner side of the kerb seen through the gap
float brFlow = (ay > HW + 40.0 && abs(dx) < BW + 200.0) ? 1.0 : 0.0;
float n1 = Texture2DSample(Noise, NoiseSampler, p / 2300.0).r;
float n2 = Texture2DSample(Noise, NoiseSampler, p / 610.0 + 0.37).r;

// ---- concrete benches
float3 co = Texture2DSample(Conc, ConcSampler, p / 820.0).rgb;
float lum = dot(co, 0.3333);
lum = lerp(0.125, lum, 0.62); co = lerp(lum.xxx, co, 0.45);
float3 c = co * FloorTint.rgb * (0.72 + 0.50 * n1);
bool inBr = ay > 1600.0;
float along = inBr ? p.y : p.x, across = inBr ? abs(dx) : ay;
float slab = floor(along / 640.0);
c *= 0.90 + 0.20 * frac(sin(slab * 12.7 + sign(inBr ? dx : p.y) * 3.1) * 437.5);     // every slab a little different
float jd = abs(frac(along / 640.0 + 0.5) - 0.5) * 640.0;
float jo = 1.0 - smoothstep(3.0, 8.0, jd);
float wallAt = inBr ? 800.0 : (abs(dx) < 950.0 ? 1550.0 : 1200.0);
float dwall = max(wallAt - across, 0.0);
// ---- wetness: near the channel, puddles, wall foot
float pud = smoothstep(0.50, 0.60, n1 * 0.62 + n2 * 0.38 + 0.05);
float damp = saturate((1.0 - smoothstep(60.0, 260.0, d + (n2 - 0.4) * 260.0)) * 0.9 + (1.0 - smoothstep(40.0, 230.0, dwall + (n1 - 0.4) * 260.0)) * 0.7);
float wetness = max(pud, damp * 0.75);
c *= lerp(1.0, 0.44, wetness);
c = lerp(c, float3(0.030, 0.045, 0.016), (1.0 - smoothstep(10.0, 150.0, dwall + (n2 - 0.4) * 160.0)) * 0.7);   // algae at the wall
c *= lerp(1.0, 0.35, jo);
c *= lerp(0.35, 1.0, saturate(dwall / 90.0));
float rough = lerp(lerp(0.75, 0.55, n2), 0.16, saturate(pud * 1.1)); rough = lerp(rough, 0.34, damp * (1.0 - pud));
float2 wn = UnpackNormalMap(Texture2DSample(WaterN, WaterNSampler, p / 520.0 + float2(T * 0.010, T * 0.006))).xy;
float3 nn = float3(wn * lerp(0.16, 0.05, pud), 1.0);

// ---- water running from the nine wall pipes to the channel
float strm = 0.0, strmR = 0.2; float3 strmC = 0.0, strmN = float3(0, 0, 1);
[branch] if (DrainOn > 0.5 && !inCh && ay > HW && ay < 1140.0) {
  float2 D[9] = { float2(550,1), float2(1550,-1), float2(4600,1), float2(4700,-1), float2(7600,1), float2(7700,-1), float2(11500,1), float2(11550,-1), float2(12350,1) };
  float best = 1e6, bdx = 0.0;
  for (int i = 0; i < 9; i++) { float dd = p.x - D[i].x; if (D[i].y * p.y > 0.0 && abs(dd) < best) { best = abs(dd); bdx = dd; } }
  if (best < 420.0) {
    float al = 1085.0 - ay;                            // 0 where the water lands, grows to the channel
    float bend = max(al, 0.0); bdx -= bend * bend * 0.00020;
    float wv = (Noise.SampleLevel(NoiseSampler, float2(ay / 900.0, 0.31 + sign(p.y) * 0.2), 5).r - 0.4) * 120.0;
    float hw = 58.0 + 0.05 * bend + wv * 0.25;
    float2 fn = UnpackNormalMap(Texture2DSampleGrad(WaterN, WaterNSampler, float2(p.x, ay + T * 190.0) / 330.0, gx / 330.0, gy / 330.0)).xy;
    float2 f2 = UnpackNormalMap(Texture2DSampleGrad(WaterN, WaterNSampler, float2(p.x + T * 25.0, ay + T * 90.0) / 170.0, gx / 170.0, gy / 170.0)).xy;
    float sdS = abs(bdx + wv * saturate(bend / 200.0)) - hw;
    float rr = length(float2(bdx / 1.3, al * 1.1));
    float sdA = min(sdS + (al < 0.0 ? 200.0 : 0.0), rr - 84.0 + f2.x * 26.0);
    strm = 1.0 - smoothstep(-7.0, 5.0, sdA);
    c *= lerp(1.0, 0.50, 1.0 - smoothstep(0.0, 80.0, sdA + (n2 - 0.4) * 60.0));                // soaked concrete beside it
    float rim = 1.0 - smoothstep(0.0, 9.0, abs(sdA + 9.0 + f2.y * 8.0));
    float thr = smoothstep(0.30, 0.75, fn.x * 0.8 + f2.x * 0.6) ;
    float splash = smoothstep(1.05, 0.10, rr / 92.0 + 0.30 - (f2.x + f2.y) * 0.55);
    strmC = lerp(c * 0.40 + WaterEdge.rgb * 0.55, FoamC.rgb, saturate(thr * 0.42 + rim * 0.22 * saturate(0.2 + f2.x * 2.5) + splash * 0.9));
    strmN = float3(fn * 0.45 + f2 * 0.20, 1.0); strmR = lerp(0.12, 0.6, splash);
    c = lerp(c, strmC, strm); rough = lerp(rough, strmR, strm); nn = lerp(nn, strmN, strm);
  }
}

// ---- stone kerb
float kerb = (1.0 - smoothstep(70.0, 74.0, d)) * (inCh ? 0.0 : 1.0);
if (kerb > 0.0 || face) {
  float s = brFlow > 0.5 ? p.y : p.x;
  float bj = abs(frac(s / 170.0) - 0.5) * 170.0; float id = floor(s / 170.0 + 0.5);
  float3 k = lerp(lum.xxx, co, 0.4) * float3(1.22, 1.12, 0.94) * (0.72 + 0.42 * frac(sin(id * 7.13) * 91.7)) * FloorTint.rgb;
  k *= lerp(0.30, 1.0, smoothstep(2.0, 7.0, 85.0 - bj));
  k *= lerp(0.32, 1.0, smoothstep(0.0, 9.0, 74.0 - d));         // dark gap to the bench
  k *= lerp(1.0, 0.62, smoothstep(0.45, 0.7, n2));
  k *= lerp(1.35, 1.0, smoothstep(4.0, 15.0, d));               // worn bright edge
  if (face) { k = lerp(k * 0.30, float3(0.014, 0.020, 0.012), 0.6); rough = 0.25; }
  c = lerp(c, k, face ? 1.0 : kerb);
  rough = lerp(rough, 0.42, face ? 0.0 : kerb); nn = lerp(nn, float3(0, 0, 1), kerb);
  float ov = face ? 0.0 : strm; c = lerp(c, k * 0.42 + strmC * 0.40, ov); rough = lerp(rough, strmR, ov); nn = lerp(nn, strmN, ov);
}

// ---- water
float water = inCh && !face ? 1.0 : 0.0;
[branch] if (water > 0.5) {
  bool wf = ay > HW + 90.0 + (n2 - 0.4) * 420.0 && abs(dx) < BW + 200.0;     // branch water: ragged line, no straight edge where it joins
  float2 fl = wf ? float2(0.0, -f.sd) : float2(1.0, 0.0);
  float2 sp = wf ? float2(pw.y * -f.sd, pw.x) : pw;       // x = downstream
  float2 g1 = wf ? gx.yx : gx, g2 = wf ? gy.yx : gy;
  float2 a1 = UnpackNormalMap(Texture2DSampleGrad(WaterN, WaterNSampler, float2((sp.x - T * Speed) / 760.0, sp.y / 420.0), g1 / float2(760, 420), g2 / float2(760, 420))).xy;
  float2 a2 = UnpackNormalMap(Texture2DSampleGrad(WaterN, WaterNSampler, float2((sp.x - T * Speed * 1.6) / 340.0, sp.y / 260.0 + 0.3), g1 / float2(340, 260), g2 / float2(340, 260))).xy;
  float2 rip = a1 * 0.65 + a2 * 0.45;
  float dep = saturate(-dw / lerp(300.0, 150.0, smoothstep(HW - 120.0, HW + 420.0, ay)));
  float3 bed = c * 0.55;
  float3 w = lerp(WaterEdge.rgb, WaterDeep.rgb, smoothstep(0.0, 0.85, dep + (n2 - 0.4) * 0.25));
  w = lerp(bed * float3(0.55, 0.85, 0.70), w, saturate(0.45 + dep * 1.6));
  w *= 1.0 + 0.55 * rip.x;                                             // light and dark sides of the ripples
  w *= lerp(0.30, 1.0, smoothstep(0.0, 46.0, -dw));                    // shade under the kerb
  float cells = Texture2DSampleGrad(Noise, NoiseSampler, float2((sp.x - T * Speed * 0.9) / 900.0, sp.y / 330.0), g1 / float2(900, 330), g2 / float2(900, 330)).r;
  float froth = (1.0 - smoothstep(5.0, 15.0, abs(-dw - 24.0 - a1.y * 26.0 - cells * 18.0))) * smoothstep(0.25, 0.55, cells + a2.x * 0.3);
  float fleck = smoothstep(0.70, 0.80, cells + a2.y * 0.22) * 0.55;
  float foam = saturate(froth * 0.75 + fleck * 0.45);
  c = lerp(w, FoamC.rgb, foam);
  float2 fn2 = wf ? float2(rip.y, rip.x * -f.sd) : rip;
  nn = float3(fn2 * 0.42, 1.0);
  rough = lerp(0.10, 0.55, foam);
}
Nrm = normalize(nn);
float wm = max(water, saturate(wetness * 1.2));
float fr = pow(1.0 - saturate(dot(V, Nrm)), 4.0);
Rough = rough;
Spec = lerp(0.35, 0.62, wm);
// wet surfaces mirror the brick vault: warm far away, cool below the manholes
float chamber = 1.0 - smoothstep(500.0, 1500.0, abs(dx));
float3 sky = lerp(float3(0.085, 0.050, 0.026), float3(0.050, 0.095, 0.105), chamber);
Emis = c * Amb.rgb + sky * fr * wm * (1.0 - rough) * Mirror;
Emis = lerp(Emis, fogC, fogA);
return c * (1.0 - fogA);
"""

RING = FOG + r"""
float2 q = float2(WP.x + WP.y * 0.7, WP.z);
float3 cc = Texture2DSample(Conc, ConcSampler, q / 520.0).rgb;
float n = Texture2DSample(Noise, NoiseSampler, float2((WP.x + WP.y) / 700.0, WP.z / 1900.0)).r;
float3 c = lerp(dot(cc, 0.3333).xxx, cc, 0.4) * Tint * (0.65 + 0.6 * n);
float low = 1.0 - smoothstep(140.0, 380.0, WP.z + (n - 0.4) * 200.0);
c = lerp(c, lerp(c * 0.42, float3(0.030, 0.042, 0.022), 0.35), low * 0.85);
c *= lerp(0.35, 1.0, saturate(WP.z / 80.0));
c *= lerp(0.5, 1.0, saturate((1500.0 - WP.z) / 700.0));
Rough = lerp(0.75, 0.32, low);
Emis = lerp(c * Amb.rgb, fogC, fogA);
return c * (1.0 - fogA);
"""

METAL = FOG + r"""
float3 an = abs(N);
float2 q = an.x > an.y ? WP.yz : (an.y > an.z ? WP.xz : WP.xy);
float3 ru = Texture2DSample(Rust, RustSampler, q / 300.0).rgb;
float n = Texture2DSample(Noise, NoiseSampler, q / 640.0 + 0.2).r;
float r = smoothstep(0.62 - RustAmt * 0.45, 0.72 - RustAmt * 0.30, n + (ru.r - 0.25) * 0.5);
float3 c = lerp(Tint * (0.75 + 0.5 * n), ru * float3(1.25, 0.85, 0.62), r);
c *= lerp(0.45, 1.0, saturate(WP.z / 110.0));
Rough = lerp(0.42, 0.85, r);
float3 V = normalize(CP - WP);
Emis = c * Amb.rgb + float3(0.05, 0.045, 0.035) * pow(1.0 - saturate(dot(V, N)), 3.0) * (1.0 - r);
Emis = lerp(Emis, fogC, fogA);
return c * (1.0 - fogA);
"""

# vertex colour rgb (sRGB coded) = base colour, uv.x = roughness, uv.y = emissive strength (0..1 -> x8), VA < 0.5 = grain on
PROP = FOG + r"""
float3 c = pow(max(VC.rgb, 0.0), 2.2);
float3 an = abs(N);
float2 q = an.z > 0.6 ? WP.xy : (an.x > an.y ? WP.yz : WP.xz);
float g1 = Texture2DSample(Noise, NoiseSampler, q / 230.0).r;
float3 so = Texture2DSample(Soil, SoilSampler, q / 240.0).rgb;
float gr = lerp(0.80 + 0.45 * g1, saturate(so.r * 2.6) * 1.15 + 0.12, step(0.78, UV.x));
c *= lerp(1.0, gr, Grain);
float3 V = normalize(CP - WP);
float fr = pow(1.0 - saturate(dot(V, N)), 3.0);
Rough = UV.x;
Emis = c * (Amb.rgb + float3(0.10, 0.09, 0.07) * saturate(N.z)) + c * UV.y * 8.0 + (c * 0.7 + float3(0.05, 0.045, 0.03)) * fr * Rim;
Emis = lerp(Emis, fogC, fogA * (1.0 - saturate(UV.y * 3.0) * 0.55));
return c * (1.0 - fogA) * (1.0 - saturate(UV.y * 2.0));
"""

HOLE = FOG + r"""
// a pipe that goes on into the wall: the disc is shaded as if the inner end lay behind it
float3 V = normalize(WP - CP);
float s = sign(WP.y - 0.0);
float2 q = float2(WP.x - OP.x, WP.z - OP.z);
float2 q2 = q + V.xz / max(abs(V.y), 0.18) * 90.0;
float r1 = length(q) / 95.0, r2 = length(q2) / 95.0;
float n = Texture2DSample(Noise, NoiseSampler, float2(atan2(q.x, q.y) * 0.5, r2 * 0.4)).r;
float wall = smoothstep(0.92, 1.30, r2);
float3 c = lerp(float3(0.0015, 0.0022, 0.0022), float3(0.050, 0.036, 0.024) * (0.5 + n), wall);
float wat = smoothstep(-48.0, -58.0, q.y) ;
c = lerp(c, float3(0.030, 0.060, 0.050) * (0.7 + 0.8 * n), wat * smoothstep(0.75, 1.2, r2 + 0.35));
return lerp(c, fogC, fogA);
"""

FALL = FOG + r"""
// falling water: glassy body, bright threads, torn edges, white only where it lands
float dx = WP.x - OP.x; float t = saturate(1.0 - WP.z / 270.0);
float a = abs(dx) / lerp(66.0, 80.0, t);
float2 n = UnpackNormalMap(Texture2DSample(WaterN, WaterNSampler, float2(dx / 170.0, (WP.z + T * 520.0) / 1050.0))).xy;
float2 m = UnpackNormalMap(Texture2DSample(WaterN, WaterNSampler, float2(dx / 80.0 + 0.3, (WP.z + T * 760.0) / 620.0))).xy;
float th = smoothstep(0.02, 0.50, n.x * 0.8 + m.x * 0.7);
float dk = smoothstep(0.05, 0.6, -n.x * 0.8 - m.x * 0.5);
float edge = 1.0 - smoothstep(0.62, 1.0, a + m.y * 0.45 + n.y * 0.35 * t);
float rim = smoothstep(0.35, 0.85, a);
float land = smoothstep(0.62, 1.0, t);
float3 c = lerp(float3(0.040, 0.095, 0.085), float3(0.150, 0.235, 0.215), saturate(0.35 + rim * 0.6 - dk * 0.6));
c = lerp(c, float3(0.62, 0.74, 0.70), saturate(th * 0.80 + land * (0.35 + m.x)));
Op = edge * saturate(0.48 + 0.42 * th + 0.25 * rim - dk * 0.20) * smoothstep(0.0, 0.04, t);
Op *= 1.0 - smoothstep(0.86, 1.0, t + m.y * 0.10) * 0.85;
return lerp(c * Bright, fogC, fogA);
"""

# disc under dirt / robots: rgb = stain colour, alpha = strength (vertex colours)
STAIN = FOG + r"""
Op = VC.a * VC.a * (1.0 - fogA);
return pow(max(VC.rgb, 0.0), 2.2);
"""

# flat fan in front of a robot: additive light on the floor (uv.x along the beam 0..1, uv.y across -1..1 mapped 0..1)
BEAM = FOG + r"""
float2 u = float2(UV.x, UV.y * 2.0 - 1.0);
float2 e = float2((u.x - 0.50) / 0.50, u.y / lerp(0.30, 0.80, u.x));
float k = saturate(1.0 - dot(e, e));
float core = saturate(1.0 - length(float2((u.x - 0.42) / 0.26, u.y / 0.34)));
float a = pow(k, 1.5) * 0.55 + smoothstep(0.0, 0.8, core) * 0.60;
return LightC * a * (1.0 - fogA);
"""

SHAFT = r"""
// daylight falling through a manhole: soft open cone, brighter at the top, slow dust
float3 V = normalize(CP - WP);
float f = abs(dot(V, normalize(N)));
float n = Texture2DSample(Noise, NoiseSampler, float2((WP.x + WP.y) / 620.0, WP.z / 1500.0 + T * 0.012)).r;
float h = saturate(WP.z / 1650.0);
float nearF = saturate((length(WP - CP) - 260.0) / 700.0);
return LightC * pow(f, 1.8) * (0.35 + 1.1 * n) * smoothstep(0.0, 0.35, h) * lerp(0.35, 1.0, h) * nearF;
"""

ROBOT = FOG + r"""
// the source texture is white (panels), blue (stripes), dark (tyres) and grey (metal): each gets its own surface here
float3 t = Texture2DSampleBias(BaseT, BaseTSampler, UV, 1.6).rgb;
float lum = dot(t, float3(0.3, 0.5, 0.2));
float blue = smoothstep(0.12, 0.26, t.b - t.r);
float light = smoothstep(0.30, 0.42, lum) * (1.0 - blue);
float side = smoothstep(13.5, 15.0, abs(LP.x));      // wheels
// the body is painted by position: the texture has broken-up white / blue patches that look like camouflage
float body = 1.0 - side;
float tank = smoothstep(20.0, 21.0, LP.z);
float band = tank * (1.0 - smoothstep(2.0, 2.5, abs(abs(LP.y - 1.0) - 14.0)));                       // two white rings on the tank
float skirt = 1.0 - smoothstep(9.5, 10.5, LP.z);                                              // dark chassis below the deck
float groove = 1.0 - 0.55 * smoothstep(0.7, 0.2, abs(LP.z - 19.6)) * step(abs(LP.x), 11.0);   // shadow line under the tank
float3 paint = Tint * (0.80 + 0.30 * saturate(lum * 1.35)) * lerp(0.80, 1.0, tank);
float3 c = lerp(paint, float3(0.60, 0.62, 0.61), band) * groove;
c = lerp(c, float3(0.045, 0.048, 0.052), skirt);
float3 wheel = lerp(float3(0.012, 0.012, 0.013), float3(0.42, 0.44, 0.45), light);
c = lerp(c, wheel, side);
float pnt = body * (1.0 - skirt);
float3 V = normalize(CP - WP);
float fr = pow(1.0 - saturate(dot(V, N)), 3.0);
Rough = lerp(lerp(0.85, 0.40, saturate(light * side)), 0.30, pnt);
Metal = side * light * 0.55;
Nrm = UnpackNormalMap(Texture2DSample(NormT, NormTSampler, UV)).xyz;
Emis = c * (Amb.rgb + float3(0.12, 0.11, 0.09) * saturate(N.z)) + (paint * 0.6 + 0.03) * fr * 0.40 * body;
Emis = lerp(Emis, fogC, fogA * 0.85);
return c * (1.0 - fogA * 0.85);
"""

AMB = ("v", (0.16, 0.17, 0.18))
# name: (code, outputs, inputs, properties, settings)
DEFS = {
    "M_SewerWall_Next": (WALL, [("Rough", F1), ("Nrm", F3), ("Emis", F3)], [
        ("WP", "wp"), ("N", "n"), ("CP", "cam"), ("Brick", T_BRICK), ("BrickN", T_BRICKN), ("Noise", T_NOISE), ("Conc", T_CONC),
        ("Tint", ("v3", (0.95, 0.72, 0.56))), ("Amb", AMB), ("LampGlow", ("s", 1.0))],
        {"": MP.MP_BASE_COLOR, "Rough": MP.MP_ROUGHNESS, "Nrm": MP.MP_NORMAL, "Emis": MP.MP_EMISSIVE_COLOR}, {"wsn": True, "spec": 0.35}),
    "M_PipeWetFloor_Next": (FLOOR, [("Rough", F1), ("Nrm", F3), ("Emis", F3), ("Spec", F1)], [
        ("WP", "wp"), ("CP", "cam"), ("T", "time"), ("Conc", T_CONC), ("Noise", T_NOISE), ("WaterN", T_WATER),
        ("HW", ("s", 330.0)), ("BW", ("s", 170.0)), ("Speed", ("s", 120.0)), ("DrainOn", ("s", 1.0)), ("Mirror", ("s", 1.0)),
        ("FloorTint", ("v", (0.92, 0.91, 0.88))), ("WaterDeep", ("v", (0.004, 0.022, 0.024))), ("WaterEdge", ("v", (0.028, 0.068, 0.058))),
        ("FoamC", ("v", (0.42, 0.52, 0.48))), ("Amb", AMB)],
        {"": MP.MP_BASE_COLOR, "Rough": MP.MP_ROUGHNESS, "Nrm": MP.MP_NORMAL, "Emis": MP.MP_EMISSIVE_COLOR, "Spec": MP.MP_SPECULAR},
        {"wsn": True}),
    "M_SewerRing_Next": (RING, [("Rough", F1), ("Emis", F3)], [
        ("WP", "wp"), ("CP", "cam"), ("Conc", T_CONC), ("Noise", T_NOISE), ("Tint", ("v3", (1.35, 1.22, 1.02))), ("Amb", AMB)],
        {"": MP.MP_BASE_COLOR, "Rough": MP.MP_ROUGHNESS, "Emis": MP.MP_EMISSIVE_COLOR}, {"spec": 0.35}),
    "M_SewerMetal_Next": (METAL, [("Rough", F1), ("Emis", F3)], [
        ("WP", "wp"), ("N", "n"), ("CP", "cam"), ("Rust", T_RUST), ("Noise", T_NOISE), ("Tint", ("v3", (0.10, 0.12, 0.12))),
        ("RustAmt", ("s", 0.45)), ("Amb", AMB)],
        {"": MP.MP_BASE_COLOR, "Rough": MP.MP_ROUGHNESS, "Emis": MP.MP_EMISSIVE_COLOR}, {"spec": 0.5}),
    "M_SewerProp_Next": (PROP, [("Rough", F1), ("Emis", F3)], [
        ("WP", "wp"), ("N", "n"), ("CP", "cam"), ("VC", "vc"), ("UV", "uv"), ("Noise", T_NOISE), ("Soil", T_SOIL),
        ("Grain", ("s", 1.0)), ("Rim", ("s", 0.6)), ("Amb", AMB)],
        {"": MP.MP_BASE_COLOR, "Rough": MP.MP_ROUGHNESS, "Emis": MP.MP_EMISSIVE_COLOR}, {"spec": 0.5}),
    "M_CleanerRobot_Next": (ROBOT, [("Rough", F1), ("Metal", F1), ("Nrm", F3), ("Emis", F3)], [
        ("WP", "wp"), ("N", "n"), ("CP", "cam"), ("LP", "lp"), ("UV", "uv"), ("BaseT", ROB + "basecolor"), ("NormT", ROB + "normal"),
        ("Tint", ("v3", (0.8, 0.03, 0.02))), ("Amb", ("v", (0.30, 0.29, 0.27)))],
        {"": MP.MP_BASE_COLOR, "Rough": MP.MP_ROUGHNESS, "Metal": MP.MP_METALLIC, "Nrm": MP.MP_NORMAL, "Emis": MP.MP_EMISSIVE_COLOR}, {"spec": 0.5}),
    "M_DrainHole_Next": (HOLE, [], [("WP", "wp"), ("CP", "cam"), ("OP", "op"), ("Noise", T_NOISE)],
                         {"": MP.MP_EMISSIVE_COLOR}, {"unlit": True}),
    "M_DrainFall_Next": (FALL, [("Op", F1)], [("WP", "wpx"), ("CP", "cam"), ("OP", "op"), ("T", "time"), ("WaterN", T_WATER), ("Bright", ("s", 0.75))],
                         {"": MP.MP_EMISSIVE_COLOR, "Op": MP.MP_OPACITY}, {"unlit": True, "blend": "TRANSLUCENT", "two": True}),
    "M_SewerStain_Next": (STAIN, [("Op", F1)], [("WP", "wp"), ("CP", "cam"), ("VC", "vc4")],
                          {"": MP.MP_EMISSIVE_COLOR, "Op": MP.MP_OPACITY}, {"unlit": True, "blend": "TRANSLUCENT"}),
    "M_RobotBeam_Next": (BEAM, [], [("WP", "wp"), ("CP", "cam"), ("UV", "uv"), ("LightC", ("v3", (0.21, 0.165, 0.085)))],
                         {"": MP.MP_EMISSIVE_COLOR}, {"unlit": True, "blend": "ADDITIVE"}),
    "M_ManholeShaft_Next": (SHAFT, [], [("WP", "wp"), ("N", "n"), ("CP", "cam"), ("T", "time"), ("Noise", T_NOISE), ("LightC", ("v3", (0.150, 0.235, 0.260)))],
                            {"": MP.MP_EMISSIVE_COLOR}, {"unlit": True, "blend": "ADDITIVE", "two": True}),
}


def no_pie():
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("PIE is running")


def _exprs(m, cls):
    return [e for e in unreal.ObjectIterator(cls) if e.get_outer() == m]


def _new(m, cls, x=-900, y=0):
    return ME.create_material_expression(m, cls, x, y)


def _source(m, name, kind, y):
    """(expression, output name); parameters and texture objects are reused when the material exists already"""
    if kind in ("wp", "wpx", "cam", "op"):
        cls = {"wp": unreal.MaterialExpressionWorldPosition, "wpx": unreal.MaterialExpressionWorldPosition,
               "cam": unreal.MaterialExpressionCameraPositionWS, "op": unreal.MaterialExpressionObjectPositionWS}[kind]
        w = _new(m, cls, -1200, y)
        if kind == "wpx":
            w.set_editor_property("world_position_shader_offset", unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
        t = _new(m, unreal.MaterialExpressionTruncateLWC, -1000, y)
        ME.connect_material_expressions(w, "", t, "")
        return t, ""
    if kind == "n":
        return _new(m, unreal.MaterialExpressionVertexNormalWS, -1000, y), ""
    if kind == "time":
        return _new(m, unreal.MaterialExpressionTime, -1000, y), ""
    if kind == "vc":
        return _new(m, unreal.MaterialExpressionVertexColor, -1000, y), ""
    if kind == "vc4":
        v = _new(m, unreal.MaterialExpressionVertexColor, -1200, y)
        a = _new(m, unreal.MaterialExpressionAppendVector, -1000, y)
        ME.connect_material_expressions(v, "", a, "A")
        ME.connect_material_expressions(v, "A", a, "B")
        return a, ""
    if kind == "uv":
        return _new(m, unreal.MaterialExpressionTextureCoordinate, -1000, y), ""
    if kind == "lp":
        return _new(m, unreal.MaterialExpressionLocalPosition, -1000, y), ""
    if isinstance(kind, tuple):
        t, v = kind
        cls = unreal.MaterialExpressionScalarParameter if t == "s" else unreal.MaterialExpressionVectorParameter
        e = next((e for e in _exprs(m, cls) if str(e.get_editor_property("parameter_name")) == name), None) or _new(m, cls, -1000, y)
        e.set_editor_property("parameter_name", name)
        e.set_editor_property("default_value", v if t == "s" else unreal.LinearColor(v[0], v[1], v[2], 1.0))
        return e, ""
    e = next((e for e in _exprs(m, unreal.MaterialExpressionTextureObject) if e.get_editor_property("desc") == name), None) \
        or _new(m, unreal.MaterialExpressionTextureObject, -1000, y)
    tx = unreal.load_asset(kind)
    e.set_editor_property("texture", tx)
    e.set_editor_property("desc", name)
    nm = tx.compression_settings == unreal.TextureCompressionSettings.TC_NORMALMAP
    S = unreal.MaterialSamplerType
    e.set_editor_property("sampler_type", S.SAMPLERTYPE_NORMAL if nm else (S.SAMPLERTYPE_COLOR if tx.srgb else S.SAMPLERTYPE_LINEAR_COLOR))
    return e, ""


def _set(m, st):
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT if st.get("unlit") else unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property("blend_mode", getattr(unreal.BlendMode, "BLEND_" + st.get("blend", "OPAQUE")))
    m.set_editor_property("two_sided", bool(st.get("two")))
    if st.get("wsn"):
        m.set_editor_property("tangent_space_normal", False)
    if "spec" in st:
        e, _ = _source(m, "Specular", ("s", st["spec"]), 700)
        ME.connect_material_property(e, "", MP.MP_SPECULAR)


def build_one(name):
    no_pie()
    code, outs, ins, props, st = DEFS[name]
    path = NEXT + name
    new = not EAL.does_asset_exist(path)
    if new:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, NEXT[:-1], unreal.Material, unreal.MaterialFactoryNew())
        print("CREATED:", path)
    else:
        m = unreal.load_asset(path)
    _set(m, st)
    main = [e for e in _exprs(m, unreal.MaterialExpressionCustom) if e.get_editor_property("desc") == "LOOK"]
    want = [n for n, _ in ins]
    c = main[0] if main else None
    if c and [str(i.get_editor_property("input_name")) for i in c.get_editor_property("inputs")] == want \
            and [str(o.get_editor_property("output_name")) for o in c.get_editor_property("additional_outputs")] == [n for n, _ in outs]:
        c.set_editor_property("code", code)
        for n, k in ins:                                    # refresh parameter defaults and textures
            if isinstance(k, tuple) or (isinstance(k, str) and k.startswith("/")):
                _source(m, n, k, 0)
    else:
        if c:
            c.set_editor_property("desc", "old")
        c = _new(m, unreal.MaterialExpressionCustom, -300, 0)
        c.set_editor_property("desc", "LOOK")
        c.set_editor_property("code", code)
        c.set_editor_property("output_type", F3)
        arr = []
        for n, _ in ins:
            i = unreal.CustomInput()
            i.set_editor_property("input_name", n)
            arr.append(i)
        c.set_editor_property("inputs", arr)
        ao = []
        for n, t in outs:
            o = unreal.CustomOutput()
            o.set_editor_property("output_name", n)
            o.set_editor_property("output_type", t)
            ao.append(o)
        c.set_editor_property("additional_outputs", ao)
        for j, (n, k) in enumerate(ins):
            e, out = _source(m, n, k, -600 + j * 70)
            if not ME.connect_material_expressions(e, out, c, n):
                raise RuntimeError("input %s.%s" % (name, n))
        for o, p in props.items():
            ok = ME.connect_material_property(c, o or "return", p) or ME.connect_material_property(c, o, p)
            if not ok:
                raise RuntimeError("output %s.%s" % (name, o))
    if name == "M_DrainFall_Next" and new is False:
        # keep the bend of the first version (sheet leaves the wall in a curve)
        wpo = [e for e in _exprs(m, unreal.MaterialExpressionCustom) if "sqrt(t)" in str(e.get_editor_property("code")) and "-sign(WP.y)" in str(e.get_editor_property("code"))]
        if wpo:
            ME.connect_material_property(wpo[0], "", MP.MP_WORLD_POSITION_OFFSET)
    ME.recompile_material(m)
    EAL.save_asset(path, False)
    return m


def build(only=None):
    for n in ([only] if only else list(DEFS)):
        if n in DEFS:
            build_one(n)
            print("OK:", n)
    if not only:
        instances()


INST = {   # name: (parent, scalars, vectors)
    "MI_SewerPipe_Next": ("M_SewerMetal_Next", {"RustAmt": 0.55}, {"Tint": (0.12, 0.15, 0.15)}),
    "MI_SewerRail_Next": ("M_SewerMetal_Next", {"RustAmt": 0.28}, {"Tint": (0.50, 0.30, 0.03)}),
    "MI_SewerIron_Next": ("M_SewerMetal_Next", {"RustAmt": 0.75}, {"Tint": (0.09, 0.09, 0.09)}),
    "MI_SewerProp_Next": ("M_SewerProp_Next", {"Rim": 0.25, "Grain": 0.6}, {}),
    "MI_RobotBody_P1_Next": ("M_CleanerRobot_Next", {}, {"Tint": (0.60, 0.008, 0.010)}),
    "MI_RobotBody_P2_Next": ("M_CleanerRobot_Next", {}, {"Tint": (0.006, 0.095, 0.62)}),
    "MI_RobotBody_P3_Next": ("M_CleanerRobot_Next", {}, {"Tint": (0.78, 0.43, 0.004)}),
    "MI_RobotBody_P4_Next": ("M_CleanerRobot_Next", {}, {"Tint": (0.008, 0.33, 0.045)}),
    "MI_RobotGear_Next": ("M_SewerProp_Next", {"Rim": 0.5, "Grain": 0.0}, {"Amb": (0.30, 0.29, 0.27)}),
    "MI_SewerDrop_Next": ("/Game/MiniGames/PipeCleaner/Wave/M_SewerDrop", {}, {"WaterColor": (0.10, 0.30, 0.29), "FoamColor": (0.60, 0.80, 0.77)}),
    "MI_SewerDirt_Next": ("M_SewerProp_Next", {"Rim": 1.1, "Grain": 1.0}, {"Amb": (0.42, 0.40, 0.36)}),
}


def instances():
    no_pie()
    for n, (par, sc, ve) in INST.items():
        p = NEXT + n
        if not EAL.does_asset_exist(p):
            unreal.AssetToolsHelpers.get_asset_tools().create_asset(n, NEXT[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            print("CREATED:", p)
        mi = unreal.load_asset(p)
        ME.set_material_instance_parent(mi, unreal.load_asset(par if par.startswith("/") else NEXT + par))
        for k, v in sc.items():
            ME.set_material_instance_scalar_parameter_value(mi, k, v)
        for k, v in ve.items():
            ME.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
        ME.update_material_instance(mi)
        EAL.save_asset(p, False)


# ---------------------------------------------------------------- reward flood: copy of M_SewerSurge with clear water
S_COLOR = """
float3 vv = normalize(V); float3 nrm = Vertical > 0.5 ? cross(d, pd) : float3(0, 0, 1);
float fres = pow(1.0 - saturate(abs(dot(vv, nrm))), 3.0);
float3 water = lerp(WaterColor * 0.55, WaterColor * 1.9, saturate(n1 * 0.8 + n3 * 0.35)) + float3(0.10, 0.17, 0.17) * fres;
float glint = smoothstep(0.66, 0.92, n2 * 0.6 + n3 * 0.5) * 0.35;
float f = saturate(crestFoam * 1.1 + smoothstep(0.45, 1.0, streak) * (0.22 + 0.25 * Churn) + fleck * 0.20 + glint);
if (Vertical > 0.5) f = saturate(smoothstep(0.35, 0.9, streak) * 0.75 + glint);
float dout = max(max(max(-WP.x, WP.x - 12614.0), abs(WP.y) - 4600.0), 0.0);
return lerp(water, FoamColor, f) * Brightness * exp(-dout / 1400.0);
"""
S_OPAC = """
float ahead = saturate(1.0 - max(along, 0.0) / FrontFadeLen);
float startFade = saturate(fromStart / 250.0);
float a = 0.66 + 0.30 * foam + 0.10 * n1;
if (abs(d.z) > 0.5) {
  float lat = abs(dot(WP - StartPos, pd)) + (n1 - 0.5) * 170.0;
  a = (0.30 + 0.75 * streak) * (1.0 - smoothstep(150.0, 300.0, lat));
}
return saturate(a * ahead * startFade) * Opacity;
"""


def surge():
    """M_SewerSurge_Next: same inputs and movement as M_SewerSurge, new colour and opacity"""
    no_pie()
    src, dst = "/Game/MiniGames/PipeCleaner/Wave/M_SewerSurge", NEXT + "M_SewerSurge_Next"
    if not EAL.does_asset_exist(dst):
        EAL.duplicate_asset(src, dst)
        print("CREATED:", dst)
    m = unreal.load_asset(dst)
    n = 0
    for e in _exprs(m, unreal.MaterialExpressionCustom):
        code = str(e.get_editor_property("code"))
        names = [str(i.get_editor_property("input_name")) for i in e.get_editor_property("inputs")]
        k = code.index("float foam = saturate(max(")
        head = code[:code.index(";", k) + 1]
        if "WaterColor" in names:
            e.set_editor_property("code", head + S_COLOR)
            n += 1
        elif "Opacity" in names:
            e.set_editor_property("code", head + S_OPAC)
            n += 1
    ME.recompile_material(m)
    EAL.save_asset(dst, False)
    return n


def errors():
    """compile state of every material of the look"""
    out = {}
    for n in DEFS:
        m = unreal.load_asset(NEXT + n)
        s = ME.get_statistics(m)
        out[n] = (s.num_pixel_shader_instructions, s.num_vertex_shader_instructions, s.num_pixel_texture_samples)
    return out

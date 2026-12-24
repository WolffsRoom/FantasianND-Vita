import sys; sys.path[:0]=['/root/w/gxm/rapidos/fonte','/root/w/gxm']
from t import *
import pickle
from compila import T,D,h
def cyc(r):
    m=re.search(r'cost: ([\d.]+)',r); return float(m[1]) if m else r[:700]
V={v[0]:v for k,v in T.items() if v and k[3]=='gxm' and v[1]!='progVertex' and v[2]=='Fantasian/PostEffect/ComplexColor'}
MATRIZ='''    float SV = _ColorGradingHSV.z * _ColorGradingHSV.w, VV = _ColorGradingHSV.w * _ColorGradingGainContrast.w; SV *= _ColorGradingGainContrast.w;
    half3 m0 = (half3)float3(0.299 * VV + 0.701 * SV, 0.587 * VV - 0.587 * SV, 0.114 * VV - 0.114 * SV), m1 = (half3)float3(0.299 * VV - 0.299 * SV, 0.587 * VV + 0.413 * SV, 0.114 * VV - 0.114 * SV), m2 = (half3)float3(0.299 * VV - 0.3 * SV, 0.587 * VV - 0.588 * SV, 0.114 * VV + 0.886 * SV);
    c = half3(dot(c, m0), dot(c, m1), dot(c, m2)); c = saturate(c + (half)(0.217637643 - 0.217637643 * _ColorGradingGainContrast.w));
'''
SIMPLES='''    c = saturate(c * (half)(_ColorGradingHSV.w * _ColorGradingGainContrast.w) + (half)(0.217637643 - 0.217637643 * _ColorGradingGainContrast.w));
'''
def grade(H): return (MATRIZ if H else SIMPLES)+'''    { half l = saturate(dot(c, (half3)(float3(0.219999999, 0.707000017, 0.0710000023) / _ColorGradingBlackLevel.y))); half k = (half)(_ColorGradingBlackLevel.x * _ColorGradingBlackLevel.z); k = k - k * l; c += (c - c * c) * k; }
    c = c * (half3)_ColorGradingGainContrast.xyz + (half3)(_ColorGradingLift.xyz * _ColorGradingGainContrast.xyz);
    c = pow(c, (half)(_ColorGradingBlackLevel.w * 2.0));
'''
VIN_C='''    { float2 q = uv - _VignetteCenter.xy; q.y *= _VignetteParams.x; half v = (half)(dot(q, q) * (2.0 / _VignetteCenter.w) - _VignetteCenter.z / _VignetteCenter.w);
    if (v > (half)0.0) { v = min(v, (half)1.0); half g = saturate((half)((uv.y - 0.5) / _VignetteParams.y + 0.5));
      half3 k = lerp((half3)_VignetteColor.xyz, (half3)_VignetteColor2.xyz, g); %sc = lerp(c, c * k%s, v); } }
'''
VIN=[VIN_C,'''    { float2 q = uv - _VignetteCenter.xy; q.y *= _VignetteParams.x; half v = saturate((half)((dot(q, q) * 2.0 - _VignetteCenter.z) / _VignetteCenter.w)); half g = saturate((half)((uv.y - 0.5) / _VignetteParams.y + 0.5));
      half3 k = lerp((half3)_VignetteColor.xyz, (half3)_VignetteColor2.xyz, g); %sc = lerp(c, c * k%s, v); }
''',
'''    { half2 q = (half2)(uv * float2(1.0, _VignetteParams.x) - _VignetteCenter.xy * float2(1.0, _VignetteParams.x)); half v = saturate(dot(q, q) * (half)(2.0 / _VignetteCenter.w) - (half)(_VignetteCenter.z / _VignetteCenter.w)); half g = saturate((half)(uv.y * (1.0 / _VignetteParams.y) + (0.5 - 0.5 / _VignetteParams.y)));
      half3 k = lerp((half3)_VignetteColor.xyz, (half3)_VignetteColor2.xyz, g); %sc = lerp(c, c * k%s, v); }
''']
def novo(s,vin=0):
    cab=s[:s.index('struct Ent')]; f=lambda q:q in s
    if '_ColorGradingHSV.x' in s or 'sin(' in s or 'sincos' in s: return None
    b=''
    b+='    float2 uv = I.uv; half4 m = tex2D(_MainTex, uv); half3 c = m.rgb;\n'
    if f('_BloomTex;') or '_BloomTex :' in s: b+='    { float2 d = _BloomTex_TexelSize.xy * (_BloomParam.z * 0.5); half4 b = tex2D(_BloomTex, uv + d); b += tex2D(_BloomTex, uv - d); d.y = -d.y; b += tex2D(_BloomTex, uv + d); b += tex2D(_BloomTex, uv - d); m += b * (half4)(_BloomColor * (_BloomParam.x * 0.25)); c = m.rgb; }\n'
    if '_VignetteBokehTex :' in s: b+='    { float2 q = uv * float2(1.0, _VignetteBokehParams.x) - _VignetteBokehCenter.xy * float2(1.0, _VignetteBokehParams.x); half v = saturate((half)(sqrt(dot(q, q)) * (2.0 / _VignetteBokehCenter.w) - _VignetteBokehCenter.z / _VignetteBokehCenter.w)) * (half)_VignetteBokehParams.z; c = lerp(c, (half3)tex2D(_VignetteBokehTex, uv).rgb, v); }\n'
    if f('_ColorGradingBlackLevel'): b+=grade('0.412999988' in s)
    if f('_VignetteColor;'):
        ad='_VignetteAdditiveColor;' in s
        b+=VIN[vin]%(('half3 z = lerp((half3)_VignetteAdditiveColor.xyz, (half3)_VignetteAdditiveColor2.xyz, g); ',' + z') if ad else ('',''))
    return cab+'struct Ent { float2 uv : TEXCOORD0; };\nhalf4 main(Ent I) : COLOR0 {\n    float4 ordem = '+' + '.join(re.findall(r'uniform float4 (\w+);',cab) or ['0.0'])+';      /* so para o compilador manter a ordem dos uniformes */\n'+b+'    return half4(c, m.a);\n}\n'
if __name__=='__main__':
    for x in sys.argv[1:]:
        s=[s for s in V if h(s)==x][0]; n=novo(s); print(x,cyc(perf(D+x+'f.gxp')),'->',[cyc(comp('n',n,*o)) for o in (('-O3','-fastmath','-nofastint'),('-O4','-fastmath','-nofastint'),('-O3','-fastmath','-nofastint','-fastprecision'),('-O2','-fastmath'))])

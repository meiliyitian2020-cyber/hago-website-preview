"""Replace paint only, preserving the baseline CSS declarations."""
import colorsys
import re

TOKEN = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\([^)]+\)')
EXACT = {'#146d58':'#755200', '#d1ff69':'#ffe500', '#19264b':'#211e16',
         '#fffdf4':'#fffdf2', '#ddfaec':'#fff4bd', '#fff':'#fff',
         'rgba(255,253,244,.96)':'rgba(255,253,242,.96)',
         'rgba(25,38,75,.08)':'rgba(33,30,22,.08)'}

def color(token):
    key = token.lower()
    if key in EXACT:
        return EXACT[key]
    if not key.startswith('#'):
        return token
    value = key[1:]
    if len(value) == 3:
        value = ''.join(c*2 for c in value)
    if len(value) not in (6, 8):
        return token
    rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
    hue, light, saturation = colorsys.rgb_to_hls(*rgb)
    if saturation < .03 or hue < .095 or hue > .72:
        return token
    new = colorsys.hls_to_rgb(.133, light, min(.98, max(.24, saturation)))
    return '#' + ''.join(f'{round(v*255):02x}' for v in new) + value[6:]

def paint_styles(page):
    def paint(match):
        css = match[1]
        output = re.sub(r'(:\s*)([^;{}]+)(?=[;}])',
                        lambda d: d[1] + TOKEN.sub(lambda t: color(t[0]), d[2]), css)
        assert TOKEN.sub('<color>', css) == TOKEN.sub('<color>', output)
        return '<style>' + output + '</style>'
    return re.sub(r'<style>(.*?)</style>', paint, page, flags=re.S)

def background(width, height):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="base" x2="1" y2="1"><stop stop-color="#fffdf4"/><stop offset="1" stop-color="#fff0a8"/></linearGradient></defs>
<rect width="1600" height="900" fill="url(#base)"/>
<g stroke="#e1bb19" stroke-width="11" stroke-linecap="round" fill="none" opacity=".27"><path d="M1320 455q72 100 145 0M1395 174v80m-40-40h80M83 663v66m-33-33h66"/><circle cx="1200" cy="232" r="16"/><circle cx="243" cy="760" r="10"/></g>
<g fill="#f2cf29" opacity=".22"><rect x="1475" y="650" width="132" height="132" rx="26" transform="rotate(18 1475 650)"/><rect x="1030" y="697" width="52" height="52" rx="10" transform="rotate(-18 1030 697)"/></g></svg>'''

SCENE = '''function sceneBackground(){return '<div class="scene-backdrop" aria-hidden="true"><i></i><svg viewBox="0 0 720 420" fill="none"><g stroke="var(--scene-line)" stroke-width="7" stroke-linecap="round"><path d="M490 258q55 72 110 0M626 110v54m-27-27h54"/><circle cx="440" cy="157" r="9"/></g><circle cx="601" cy="349" r="11" fill="var(--scene-line)"/><rect x="652" y="295" width="82" height="82" rx="15" transform="rotate(19 652 295)" fill="var(--scene-yellow)"/></svg></div>';}'''


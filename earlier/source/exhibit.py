from pathlib import Path
from look import build
s=build(Path('refs/parent.html'))
s=s.replace('</body>',"""<style>
aside,footer{position:fixed;left:5vw;pointer-events:none;color:#eff3f5;font:15px/1.5 system-ui;max-width:29vw}
aside{top:10vh}footer{bottom:7vh;color:#a6bac6;font-size:12px}strong{font:normal clamp(36px,4vw,86px)/1.04 Georgia;display:block;margin:15px 0}small{font:bold 11px system-ui;letter-spacing:.16em;color:#efaf6a}button{cursor:pointer;pointer-events:auto;font:inherit;color:white;background:none;border:0;border-bottom:1px solid #eaab64;padding:5px 0}
@media(max-aspect-ratio:1/1){aside,footer{max-width:90vw}aside{top:3vh}footer{bottom:2vh}strong{font-size:28px;margin:4px 0}aside{font-size:13px}footer{font-size:10px}}
</style>
<aside><small>OXYGEN TURBINE</small><strong>A hair of heat</strong><button id=apart>Drag right to take it apart →</button></aside>
<footer>Engine Teams · 1.8 m scale figure<br>Calculated, never built. Order unproven.</footer>
<script>
const btn=document.getElementById('apart');
function toggle(){if(window.wheel)wheel.goto({open:wheel.state.open>.49?0:1},800)}
btn.onclick=toggle;window.addEventListener('keydown',e=>{if(window.wheel&&['ArrowRight','ArrowLeft'].includes(e.key))wheel.set({open:wheel.state.open+(e.key==='ArrowLeft'?-.1:.1)})})
window.addEventListener('wheelchange',e=>btn.textContent=e.detail.open>.49?'← Drag left to bring it back':'Drag right to take it apart →')
</script></body>""")
Path('build/study/index.html').write_text(s)

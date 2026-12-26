// Feed the present-media film command the offline page, preserving its frame clock.
// The local adaptation reads file URLs, allowing no HTTP service or asset traffic.
// The film tool itself ("present-media kit") is not in this repository. Set PRESENT_MEDIA to your own copy;
// without it this file only documents how the 22 second film was cut.
import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
const kit=resolve(process.env.PRESENT_MEDIA||'skills/present-media/kit')
let cmd=fs.readFileSync(kit+'/cmd/film.mjs','utf8')
cmd=cmd.replaceAll("from '../lib/", "from '"+pathToFileURL(kit+'/lib/').href)
 .replace('server = await serve(dirname(source))','server={close(){}}')
 .replace(/const url = .*server.address.*\n/,'const url = '+JSON.stringify(pathToFileURL(resolve('build/index.html')).href)+'\n')
 .replace("'-preset', 'slow'","'-threads','2','-preset','fast'")
// Keep individual captures when a long software-rendered shoot is interrupted.
cmd=cmd.replace("tmp = mkdtempSync(join(tmpdir(), 'present-film-'))","tmp = resolve('review/frames-'+(opt.every>1?'animatic':'release'))")
.replace("mkdirSync(dir); return shoot","mkdirSync(dir,{recursive:true}); return shoot")
.replace("rmSync(tmp, { recursive: true, force: true })","console.log('frame archive',tmp)")
.replace("if (keep) writeFileSync", "if (keep) console.log('frame',i); if (keep) writeFileSync")
.replace('if (scene.frame) await br.eval', "if (existsSync(join(dir,String(i/every).padStart(5,'0')+'.png'))) continue; if (scene.frame) await br.eval")
if(cmd.includes('await serve(')) throw Error('Unexpected media kit version')
const film=(await import('data:text/javascript;base64,'+Buffer.from(cmd).toString('base64'))).default
const sheet=process.argv.includes('--sheet')
const fps=sheet?1:10
const spec={
  name:'film',source:'build/index.html',ready:'()=>!!window.wheel',poster:2,
  width:540,height:675,scale:sheet?1:2,fps,crf:16,
  css:`#story,#notes,#machineCover,#pins,#scrim,#wheelSite{display:none!important}
  body{background:#050b10} #machine{pointer-events:none}
  body::after{content:'';pointer-events:none;position:fixed;inset:0;background:linear-gradient(transparent 62%,#030a12f2 80%);z-index:101}
  html>div:last-child>div:first-child{font:normal 7.8vw/1.04 Georgia!important;color:#ffce98}
  html>div:last-child>div:nth-child(2){font:normal 3.75vw/1.25 system-ui!important;color:white}
  #story.dew{display:block!important;z-index:99;text-align:center;top:2vh!important}
  #story.dew>*{display:none}#story.dew #gain,#story.dew .track,#story.dew .bar{display:block}#story.dew #gain{font:normal 11vw Georgia}#story.dew .bar{margin:0;height:7px;transition:none;}
  `,
  scenes:[{name:'wheel',seconds:22,
    setup:"()=>{change('gap');window.last='gap';window.changeOnce=s=>{if(last!==s){change(s);last=s}}}",
    frame:`(t)=>{
      const step=(x)=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
      if(t<1.1)wheel.set({gap:.24+.08*step(t)});
      else if(last==='gap'&&t<5&&wheel.state.gap!==.32)wheel.set({gap:.32});
      if(t>=5&&t<7)changeOnce('start');
      if(t>=7&&t<8.5){changeOnce('start');wheel.set({open:step((t-7)/1.5)})}
      if(t>=8.5&&t<10)changeOnce('stage');
      if(t>=10&&t<16){
        changeOnce('dew');
        if(t>=13&&!mended){mended=true;setFaults();render()}
        const b=document.querySelector('#story .bar');
        b.style.width=(100-82.7*step((t-13)/.8))+'%';
      }
      if(t>=16&&last!=='rain'){phase=2;changeOnce('rain');replay();if(t>16.01)dispatchEvent(new Event('resize'))}
    }`,
    say:[[0,2.4,'One hair wider','The ring lifts 0.080 mm. More gas slips past.'],
    [2.4,5,'+0.18 to +3.46 K','Extra heat to do the same work. Provisional range at the inferred throat.'],
    [5,8.5,'Two small fires','Each drives a pump. Look inside the oxygen turbine.'],
    [8.5,10,'Mend a blade','Recover one point of efficiency.'],
    [10,13,'Less heat needed','Separate check. The same pressure ratio lets the fire cool this much.'],
    [13,16,'Only a sixth remains','Keep the gas dry and the pressure drop must shrink.'],
    [16,19.4,'When drops appear','Redrawn throat. First dew at 517 to 547 K. Fog follows at 513 to 517 K.'],
    [19.4,22,'Can it go colder?','502 to 508 K if metal stays dry. Calculated, never built. Based on Engine Teams.']]
  }]
}
console.log(await film.run({spec,opt:{out:sheet?'review':'build',every:sheet?2:1},specPath:'film.json'}))

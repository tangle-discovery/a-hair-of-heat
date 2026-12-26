// Export precisely the stage mesh used by the offline WebGL page.
// node export.mjs scene.html 1 0.24 > stage.json   (macro fraction, radial gap mm)
import fs from "node:fs";
import vm from "node:vm";
const [filename,macro='0',gap='0.24']=process.argv.slice(2);
const text=fs.readFileSync(filename,"utf8");
const js=text.slice(text.indexOf('<script>')+8,text.indexOf('function witness(){'))
 .replace("const canvas=document.querySelector('#machine');","const canvas=null;");
if(!js.includes('function sectionStage(')) throw Error('Run look.py to create the scene first.');
const command=`
 const stage=sectionStage(sectionDimensions);
 stage.setGap(inputGap);
 stage.hair.visible=stage.hair.visible&&inputMacro>.35;
 stage.stator.position.z=-58*(1-ease(.05,.65,inputMacro));
 return stage.exportMesh();
})();`;
const meshes=vm.runInNewContext(js+command,{inputMacro:+macro,inputGap:+gap},{timeout:15000,contextCodeGeneration:{strings:false,wasm:false}});
process.stdout.write(JSON.stringify(meshes));

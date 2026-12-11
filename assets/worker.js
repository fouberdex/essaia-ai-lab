/* Execution on the student's device. No server-side arbitrary code. */
const CDN='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
let runtime;
const send=(type,data={})=>postMessage({type,...data});
self.onmessage=async({data})=>{
 if(data.type!=='run')return;
 try{
  if(!runtime){send('status',{text:'Téléchargement du moteur Python…'});importScripts(CDN+'pyodide.js');runtime=await loadPyodide({indexURL:CDN});runtime.setStdout({batched:s=>send('stdout',{text:s})});runtime.setStderr({batched:s=>send('stderr',{text:s})});}
  send('status',{text:'Chargement des bibliothèques scientifiques…'});
  await runtime.loadPackagesFromImports(data.code+'\nimport matplotlib\nimport matplotlib.pyplot');
  runtime.FS.mkdirTree('/lab');runtime.FS.chdir('/lab');
  for(const f of runtime.FS.readdir('/lab'))if(f!=='.'&&f!=='..'){try{runtime.FS.unlink('/lab/'+f)}catch{}}
  for(const [name,body] of Object.entries(data.files))runtime.FS.writeFile('/lab/'+name,body);
  const scope=runtime.toPy({});
  try{
   runtime.runPython('import matplotlib\nmatplotlib.use("Agg", force=True)\nimport matplotlib.pyplot as plt\nimport io, base64\nfrom js import postMessage\nfrom pyodide.ffi import to_js\nplt.close("all")\nplt.rcParams.update({"figure.figsize":(7.2,4.2),"figure.dpi":110,"axes.grid":True,"grid.alpha":0.18})\ndef browser_show(*args, **kwargs):\n    for n in plt.get_fignums():\n        fig=plt.figure(n)\n        buf=io.BytesIO()\n        fig.savefig(buf,format="png",bbox_inches="tight")\n        postMessage(to_js({"type":"figure","base64":base64.b64encode(buf.getvalue()).decode("ascii")},dict_converter=__import__("js").Object.fromEntries))\n    plt.close("all")\nplt.show=browser_show');
   send('status',{text:'Exécution du script…'});await runtime.runPythonAsync(data.code,{globals:scope});runtime.runPython('browser_show()');
   for(const name of runtime.FS.readdir('/lab')){if(name==='.'||name==='..'||name in data.files)continue;try{let bytes=runtime.FS.readFile('/lab/'+name);if(bytes.length<=5000000)send('file',{name,bytes});}catch{}}
   send('done');
  }finally{scope.destroy();}
 }catch(error){send('error',{text:String(error)});}
};

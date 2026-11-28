require('./release-eye-browser.cjs');
(async()=>{try{await eyeReady;const count=await require('./release-lid-review.cjs')({people:['dorothy','alice','sarah']});console.log('RELEASE_NATIVE_EYES_COMPLETE',count);}finally{if(global.eyeBrowser)await global.eyeBrowser.close();}})().catch(e=>{console.error(e.stack);process.exitCode=1;});

// Reuse the original isolated survey contracts, adding collaborator-specific checks.
const fs=require('node:fs'),path=require('node:path');
let test=fs.readFileSync(path.join(__dirname,'test_pair_decision_survey.cjs'),'utf8');
test=test.replace("'results/extra4/pair-decisions01'","'outputs/extra4-pair-survey-v1'");
test=test.replace('document:{getElementById:el','document:{body:{classList:{toggle(){}}},getElementById:el');
test=test.replace("h.el('export').onclick();assert.equal(h.downloads.length,1);", "h.el('export').onclick();assert.equal(h.downloads.length,0);assert.equal(h.alerts.length,1);h.el('reviewer').value='Reviewer A';h.el('reviewer').input();h.el('export').onclick();assert.equal(h.downloads.length,1);");
test=test.replace("noStorage.el('export').onclick();assert.equal(noStorage.downloads.length,1);", "noStorage.el('reviewer').value='Reviewer B';noStorage.el('reviewer').input();noStorage.el('export').onclick();assert.equal(noStorage.downloads.length,1);");
test=test.replace("console.log(JSON.stringify({status:", `
 assert.equal(a.payload().package_id,'extra4-pair-survey-v1');
 assert.equal(a.payload().recommendations_revealed_at,null);
 assert.ok(a.payload().review_session_id);
 const initialSession=a.payload().review_session_id;
 h.el('reveal').onclick();assert.ok(a.payload().recommendations_revealed_at);
 const revealTime=a.payload().recommendations_revealed_at;h.el('reveal').onclick();assert.equal(a.payload().recommendations_revealed_at,revealTime);
 const reloaded=harness(h.storage);assert.equal(reloaded.api.payload().recommendations_revealed_at,revealTime);
 h.el('newReviewer').onclick();assert.notEqual(a.payload().review_session_id,initialSession);
 assert.equal(a.payload().recommendations_revealed_at,null);assert.equal(a.payload().reviewer,'');
 assert.ok(Object.values(a.payload().pairs).every(r=>r.decision==='pending'));
 assert.ok(Object.values(a.payload().units).every(r=>r.decision==='pending'));
 assert.equal(downloaded.reviewer,'Reviewer A');assert.equal(downloaded.review_session_id,initialSession);
 assert.ok(h.downloads[0].includes('Reviewer_A'));
 const wrong=JSON.parse(JSON.stringify(downloaded));wrong.package_id='another';assert.throws(()=>a.validate(wrong));
 console.log(JSON.stringify({collaborator_tests:['reviewer required for export','reviewer-qualified filename','unique session ID','reveal timestamp persisted','new reviewer resets answers and exposure','package identity validation'],status:`);
new Function('require','__dirname',test)(require,__dirname);

if(mobile)mobile.append({page,label,table,end,txt,teal,gray,flow:flows?diagram:null});
if(flows)for(const f of flows.pages){page('','',f.source);diagram()}
if(features)await features.build({page,table,img,helpers:()=>flows.draw(n,s,txt)});
if(transfer)await transfer.build({page,table,img,helpers:()=>flows.draw(n,s,txt)});
if(stories)await stories.build({page,table,img,helpers:()=>flows.draw(n,s,txt)});
completePage();
if(team) team.prepare(deck,all,tables,charts);
for(let [i,r] of all.entries())deck.slides.items[i].speakerNotes.text=r.notes+(vn?'\n\nNguồn đối chiếu\n':'\n\nSources\n')+[r.source,...r.files].join('\n');
fs.writeFileSync(path.join(tmp,'notes.json'),JSON.stringify(all,null,2));
const candidatePath=path.join(tmp,'draft.pptx');
await(await PresentationFile.exportPptx(deck)).save(candidatePath);
console.log('Draft',n);
if(process.env.PREVIEW!=='1'){
if(features){
 const {execFileSync}=await import('node:child_process');
 execFileSync('pwsh',['-NoProfile','-File',path.join(dir,'code/keepCharts.ps1'),dir],{stdio:'inherit'});
}
const SK=process.env.PRESENTATION_SKILL;
const {finalizePresentation}=await import(pathToFileURL(path.join(SK,'container_tools/artifact_tool_utils.mjs')).href);
const finalPath=path.join(tmp,'final',process.env.DECK_NAME+'.pptx');
await finalizePresentation({workspaceDir:dir,candidatePath:features?path.join(tmp,"combined.pptx"):candidatePath,finalPath,pythonExecutable:process.env.BUNDLE_ROOT+'/python/python.exe',integrityValidatorPath:path.join(SK,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SK,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],fontPolicy:{basis:'design',families:[font]},requiredNativeTableOwnerSlides:tables,requiredNativeChartOwnerSlides:[...new Set(charts)],chartSources:features?undefined:chartSources,materializeLiteralChartWorkbooks:!features,verifyArtifactToolImport:true,receiptPath:path.join(tmp,process.env.DECK_NAME+'.validation.json')});
console.log(finalPath);
const notesFile=stories?'Speaker_notes_VI_E11_Stories.md':transfer?'Speaker_notes_VI_E11_Transfer.md':features?'Speaker_notes_VI_E11_Features.md':flows?'Speaker_notes_VI_E11_Flows.md':mobile?'Speaker_notes_VI_E11_Mobile.md':team?'Speaker_notes_VI_E11.md':vn?'Speaker_notes_VI.md':'Speaker_notes.md';
const intro=stories?stories.guide:team?team.guide+(transfer?transfer.guide:features?features.guide:'')+(mobile?mobile.guide:"")+(flows?flows.guide:""):vn?'# Ghi chú bảo vệ đồ án DentalSelfie\n\n':'# DentalSelfie defense notes\n\n';
fs.writeFileSync(path.join(tmp,notesFile),intro+all.map(({title,notes,source,files},i)=>'## '+(i+1)+'. '+title+'\n\n'+notes+(vn?'\n\nNguồn đối chiếu\n\n':'\n\nEvidence\n\n')+[source,...new Set(files)].map(f=>'- '+f).join('\n')).join('\n\n')+'\n');
}










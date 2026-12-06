const form=document.getElementById('downloadForm');
const urlInput=document.getElementById('videoUrl');
const statusEl=document.getElementById('status');
const preview=document.getElementById('preview');
const previewBtn=document.getElementById('previewBtn');
const downloadBtn=document.getElementById('downloadBtn');

previewBtn.addEventListener('click',async()=>{
  statusEl.textContent='Checking video…'; preview.classList.add('hidden');
  try{
    const res=await fetch('/api/info',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:urlInput.value})});
    const data=await res.json(); if(!res.ok) throw new Error(data.error||'Unable to preview this link.');
    document.getElementById('videoTitle').textContent=data.title||'TikTok video';
    if(data.thumbnail){document.getElementById('thumb').src=data.thumbnail;document.getElementById('thumb').style.display='block'}else{document.getElementById('thumb').style.display='none'}
    preview.classList.remove('hidden'); statusEl.textContent='Video link checked.';
  }catch(e){statusEl.textContent=e.message}
});

form.addEventListener('submit',async(e)=>{
  e.preventDefault(); statusEl.textContent='Preparing your video…'; downloadBtn.disabled=true;
  try{
    const res=await fetch('/api/download',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:urlInput.value})});
    if(!res.ok){const data=await res.json();throw new Error(data.error||'Download failed.')}
    const blob=await res.blob(); const file=new File([blob],'TikSave-video.mp4',{type:blob.type||'video/mp4'});
    if(navigator.canShare && navigator.canShare({files:[file]})){
      await navigator.share({files:[file],title:'TikSave video'});
      statusEl.textContent='Choose Save Video in the iPhone share sheet to save it to Photos.';
    }else{
      const objectUrl=URL.createObjectURL(blob);const a=document.createElement('a');a.href=objectUrl;a.download='TikSave-video.mp4';document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(objectUrl);
      statusEl.textContent='Video downloaded. Open the file, tap Share, then Save Video to add it to Photos.';
    }
  }catch(e){statusEl.textContent=e.message||'Download cancelled or failed.'}
  finally{downloadBtn.disabled=false}
});

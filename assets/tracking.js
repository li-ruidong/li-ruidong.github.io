// Display the last three reconstructions relative to their lower silhouette.
// This is a change of viewing coordinates only, not a measurement of a loading platen.
(() => {
  if (!("ImageDecoder" in window)) return;
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const photos = [...document.querySelectorAll(".tracking .example-grid picture")].slice(-3);
  if (photos.length !== 3) return;
  async function decode(picture) {
    const source = picture.querySelector("img");
    const response = await fetch(source.src);
    if (!response.ok) throw Error("GIF response unavailable");
    const decoder = new ImageDecoder({type:"image/gif", data:await response.arrayBuffer()});
    await decoder.tracks.ready;
    const frames = [];
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    const ctx = canvas.getContext("2d",{willReadFrequently:true});
    let duration = 0;
    try {
      for (let i=0; i<decoder.tracks.selectedTrack.frameCount; i++) {
        const {image} = await decoder.decode({frameIndex:i});
        const w=image.displayWidth, h=image.displayHeight;
        canvas.width=w; canvas.height=h;
        ctx.drawImage(image,0,0);
        duration += image.duration / 1000;
        image.close();
        const pixels=ctx.getImageData(0,0,w,h);
        const rgba=pixels.data;
        let bottom=h-1;
        outer: for (; bottom>=0; bottom--) {
          for (let j=4*bottom*w;j<4*(bottom+1)*w;j+=4) {
            if(rgba[j+3]>127 && Math.min(rgba[j],rgba[j+1],rgba[j+2])<230) break outer;
          }
        }
        if(bottom<0) throw Error("Empty specimen frame");
        frames.push({pixels, offset:h-1-bottom, end:duration});
      }
    } finally {decoder.close();}
    return {frames,duration,picture,canvas,ctx,index:-1};
  }
  let clips, started, request, busy=false;
  function paint(time) {
    if (motion.matches||document.hidden) return;
    if(started==null) started=time;
    for(const item of clips) {
      const at=(time-started)%item.duration;
      const index=item.frames.findIndex(f=>f.end>at);
      if(index===item.index)continue;
      item.index=index;
      const f=item.frames[index];
      item.ctx.clearRect(0,0,item.canvas.width,item.canvas.height);
      item.ctx.putImageData(f.pixels,0,f.offset);
    }
    request=requestAnimationFrame(paint);
  }
  async function update(){
    cancelAnimationFrame(request);
    if(busy||motion.matches||document.hidden)return;
    if(!clips){
      busy=true;
      try{
        clips=await Promise.all(photos.map(decode));
        for(const item of clips){
          item.picture.append(item.canvas);
          item.picture.classList.add("registered");
        }
      }catch{ return; }finally{busy=false;}
    }
    request=requestAnimationFrame(paint);
  }
  document.addEventListener("visibilitychange",update);
  motion.addEventListener("change",update);
  update();
})();

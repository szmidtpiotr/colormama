from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,subprocess
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    page=browser.new_page()
    page.goto(Path('output/Colormama-symulacja.html').resolve().as_uri()+'#clip')
    page.wait_for_function('window.loaded')
    encoder=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','15','-vcodec','mjpeg','-i','-','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','output/Colormama-porownanie.mp4'],stdin=subprocess.PIPE)
    page.evaluate("""() => {
      const film=document.createElement('canvas');film.width=1440;film.height=810;
      const g=film.getContext('2d');canvas.width=1440;canvas.height=374;
      window.renderFrame=(f)=>{
        ind=Math.floor(f/150);let step=f%150,s=sets[ind];
        progress=Math.min(.99,step/67);view=step<85?0:step<115?1:3;
        draw();g.fillStyle='#151b1c';g.fillRect(0,0,1440,810);
        g.fillStyle='#9ee6d7';g.font='23px sans-serif';g.fillText('COLORMAMA    /    WS2812B                                 '+(ind+1)+'   /   3',65,72);
        g.fillStyle='#ffeed6';g.font='56px Georgia';g.fillText('Napis '+s.w/10+' cm    ·    '+s.n+' LED',65,156);
        g.drawImage(canvas,0,205);g.font='32px sans-serif';
        g.fillText('Deska '+s.W/10+' × '+s.H/10+' cm    /    '+(ind?'Osobne obudowy za deską':'Wkładki w literach'),65,654);
        g.fillStyle='#9ee6d7';g.font='25px sans-serif';g.fillText(['Front    •    Rysowanie napisu','Rozmieszczenie diod od frontu','','Tył    •    Ranty i uszka    /    prześwit między obudowami '+s.gap.toFixed(2).replace('.',',')+' mm'][view],65,717);
        g.fillRect(65,758,1310*(f+1)/450,3);
        return film.toDataURL('image/jpeg',.91).split(',')[1]
      }
    }""")
    for f in range(450):
        if f%75==0:print(f,flush=True)
        encoder.stdin.write(base64.b64decode(page.evaluate('renderFrame('+str(f)+')')))
    encoder.stdin.close()
    assert encoder.wait()==0
    browser.close()

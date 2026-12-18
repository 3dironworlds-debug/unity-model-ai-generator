"""Actual loopback browser tests and screenshots; no live inference."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import threading
import zipfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
MOCK = r"""() => {
 window.testRequests=[]; window.testMode='ok';
 window.fetch=async (url,opt)=>{
  const data=JSON.parse(opt.body);
  testRequests.push({data,options:{redirect:opt.redirect,credentials:opt.credentials,cache:opt.cache,referrerPolicy:opt.referrerPolicy}});
  const name=data.messages[1].content.split('\n')[0];
  const example=name.includes('ExampleUsage.cs');
  const fixture=testMode==='wrong'?'public class WrongName {}':example?'public class ExampleUsage { public int Test() { return new Perceptron().Predict(1f); } }':'public class Perceptron {\n    private float weight = 1f;\n    public int Predict(float x) { return x * weight >= 0 ? 1 : 0; }\n}';
  if(testMode==='error' && example)return {ok:false,status:503};
  if(testMode==='hold')return new Promise((resolve,reject)=>opt.signal.addEventListener('abort',()=>reject(new Error('aborted')),{once:true}));
  return {ok:true,json:async()=>({choices:[{finish_reason:testMode==='length'?'length':'stop',message:{content:fixture}}]})};
 };
}"""
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output-dir',type=Path,default=ROOT/'assets')
    args=parser.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT)))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as p:
            launch={}
            if os.environ.get('CHROMIUM_PATH'):
                launch['executable_path']=os.environ['CHROMIUM_PATH']
            elif os.name=='nt' and os.environ.get('PLAYWRIGHT_CHANNEL','msedge'):
                launch['channel']=os.environ.get('PLAYWRIGHT_CHANNEL','msedge')
            if os.name!='nt':
                launch['args']=['--no-sandbox']
            try:
                browser=p.chromium.launch(**launch)
            except Exception:
                if launch.get('channel')=='msedge':
                    launch.pop('channel')
                    browser=p.chromium.launch(**launch)
                else:
                    raise
            with browser:
                ctx=browser.new_context(viewport={'width':1440,'height':1050},accept_downloads=True)
                page=ctx.new_page()
                errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
                # Block all non-loopback requests in this mock test, independent of the JS fixture.
                page.route('**/*',lambda route: route.continue_() if route.request.url.startswith(f'http://127.0.0.1:{server.server_port}/') else route.abort())
                page.goto(f'http://127.0.0.1:{server.server_port}/')
                page.evaluate(MOCK)
                assert page.locator('.model-btn').count()==16
                page.locator('[data-model=perceptron]').click()
                page.screenshot(path=str(args.output_dir/'interface-en.png'))
                page.click('#fa')
                assert page.locator('html').get_attribute('dir')=='rtl'
                assert 'مهندسی انسانی' in page.locator('footer').inner_text()
                page.screenshot(path=str(args.output_dir/'interface-fa.png'))
                page.reload()
                assert page.locator('html').get_attribute('dir')=='rtl'
                page.evaluate(MOCK)
                page.click('#en')
                page.locator('[data-model=perceptron]').click()
                print('PASS 1: bilingual layout, persisted preference and captures')

                page.click('#generateBtn')
                page.get_by_text('Generation complete.',exact=True).wait_for()
                req=page.evaluate('testRequests')
                assert len(req)==2 and 'public class Perceptron' in req[1]['data']['messages'][1]['content']
                assert req[0]['options']=={'redirect':'error','credentials':'omit','cache':'no-store','referrerPolicy':'no-referrer'}
                assert page.locator('#code').inner_text().startswith('public class Perceptron')
                page.locator('#outputSection').screenshot(path=str(args.output_dir/'output-mock-en.png'))
                page.click('#fa')
                page.locator('#outputSection').screenshot(path=str(args.output_dir/'output-mock-fa.png'))
                page.click('#en')
                print('PASS 2: two-file generation, transport options and mock output captures')

                with page.expect_download() as dl:
                    page.click('#downloadAllBtn')
                with zipfile.ZipFile(dl.value.path()) as z:
                    assert z.namelist()==['Perceptron.cs','ExampleUsage.cs'] and z.testzip() is None
                    assert b'public class Perceptron' in z.read('Perceptron.cs')
                print('PASS 3: ZIP contents and CRC')

                page.uncheck('#include-model');page.uncheck('#include-example');page.click('#generateBtn')
                assert 'Select at least one' in page.locator('#message').inner_text()
                page.check('#include-model');page.check('#include-example')
                page.locator('[data-model=custom]').click();page.click('#generateBtn')
                assert 'Describe your custom' in page.locator('#message').inner_text()
                print('PASS 4: validation')

                page.locator('[data-model=perceptron]').click()
                page.fill('#endpoint','http://example.org/v1/chat/completions')
                before=page.evaluate('testRequests.length')
                page.click('#generateBtn')
                assert 'Use HTTPS' in page.locator('#message').inner_text()
                assert page.evaluate('testRequests.length')==before
                page.fill('#endpoint','http://127.0.0.1:8080/v1/chat/completions')
                print('PASS 5: insecure remote request blocked before sending')

                page.evaluate("testMode='error'")
                page.click('#generateBtn')
                page.get_by_text('Generation failed.',exact=False).wait_for()
                assert page.locator('#tabs button').count()==1
                assert 'Server HTTP error 503' in page.locator('#message').inner_text()
                page.click('#fa')
                assert 'خطای HTTP سرور 503' in page.locator('#message').inner_text()
                assert 'Server HTTP error' not in page.locator('#message').inner_text()
                page.click('#en')
                print('PASS 6: partial result and retranslated error detail')

                for mode,expected in [('length','The model hit its output limit.'),('wrong','The expected C# type')]:
                    page.evaluate(f"testMode='{mode}'")
                    page.click('#generateBtn')
                    page.get_by_text(expected,exact=False).wait_for()
                    assert not page.locator('#outputSection').is_visible()
                print('PASS 7: stale outputs, truncation and wrong type rejection')

                page.evaluate("testMode='hold'")
                page.click('#generateBtn');page.click('#stopBtn')
                page.get_by_text('Stopped. Completed files are preserved.',exact=True).wait_for()
                print('PASS 8: cancellation')

                page.set_viewport_size({'width':390,'height':844});page.click('#fa')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert not errors,errors
                print('PASS 9: mobile RTL layout and no page errors')
                (args.output_dir/'SCREENSHOTS.md').write_text(
                    '# Actual v1.0.1 browser screenshots\n\n'
                    'The actual application was rendered on loopback. AI output uses deterministic mock responses, not live inference or Unity-compiled C#.\n\n'
                    '## English\n\n![English interface](interface-en.png)\n\n![Mock English output](output-mock-en.png)\n\n'
                    '## فارسی\n\n![Persian interface](interface-fa.png)\n\n![Mock Persian output](output-mock-fa.png)\n',encoding='utf-8')
                ctx.close()
    finally:
        server.shutdown();server.server_close();thread.join(timeout=3)

if __name__=='__main__':
    main()

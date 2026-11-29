"""Run against the local development server; creates and removes its own account."""
import json,secrets,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
from playwright.sync_api import sync_playwright
username='browser_'+secrets.token_hex(5)
password=secrets.token_urlsafe(24)
results=[]
try:
 with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1050})
    errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto('http://127.0.0.1:8000/');page.screenshot(path='docs/screenshots/desktop.png',full_page=True)
    assert page.get_by_role('heading',name='Your next integration starts here.').is_visible();results.append('desktop homepage')
    page.goto('http://127.0.0.1:8000/register/')
    page.fill('#id_username',username);page.fill('#id_password1',password);page.fill('#id_password2',password)
    page.locator('.formbox form button').click();page.wait_for_url('**/dashboard/');results.append('registration and session')
    page.fill('input[name=name]','Browser smoke key');page.get_by_role('button',name='Create test key +').click()
    assert page.get_by_text('Copy your secret now.',exact=False).is_visible();results.append('key creation')
    page.goto('http://127.0.0.1:8000/playground/')
    page.select_option('#target','/v1/account');page.click('#execute')
    page.wait_for_function("() => document.querySelector('#result').textContent.includes('username')")
    assert username in page.locator('#result').inner_text();results.append('authenticated playground request')
    page.click('#save-request');page.wait_for_function("() => document.querySelector('#feedback').textContent.includes('saved')");results.append('saved request')
    page.select_option('#target','/v1/tools/echo');page.select_option('#method','POST');page.fill('#body','{"hello":"world"}');page.click('#execute')
    page.wait_for_function("() => document.querySelector('#result').textContent.includes('world')");results.append('POST playground echo')
    for route in ['apis','analytics','collections','webhooks','security','monitoring']:
        response=page.goto('http://127.0.0.1:8000/workspace/'+route+'/');assert response.status==200
    results.append('all workspace pages')
    page.goto('http://127.0.0.1:8000/dashboard/');assert page.locator('.stat').first.inner_text().split()[0]!='0';results.append('actual dashboard usage')
    page.set_viewport_size({'width':390,'height':844});page.goto('http://127.0.0.1:8000/');page.screenshot(path='docs/screenshots/mobile.png',full_page=True)
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth');results.append('mobile homepage no horizontal overflow')
    assert not errors,errors;results.append('no JavaScript page errors')
    browser.close()
finally:
 get_user_model().objects.filter(username=username).delete()
Path('docs/BROWSER_TEST_RESULTS.json').write_text(json.dumps({'passed':results,'account_removed':True},indent=2))
print(json.dumps(results,indent=2))

const assert = require("node:assert/strict");
const {chromium} = require("playwright-core");
(async () => {
  const browser = await chromium.launch({channel:"chrome"});
  try {
    const page = await browser.newPage({locale:"es-MX",colorScheme:"light"});
    await page.goto("file://"+process.cwd()+"/_site/index.html");
    const html = page.locator("html"), theme = page.locator("#theme");
    assert.equal(await html.getAttribute("lang"),"es");
    assert.equal(await theme.innerText(),"Modo claro");
    await page.keyboard.press("Tab");
    await page.keyboard.press("Enter");
    assert.equal(await page.evaluate(()=>document.activeElement.id),"lead");
    await theme.focus();
    await page.keyboard.press("Space");
    await page.selectOption("#language","ar");
    await page.reload();
    assert.equal(await html.getAttribute("dir"),"rtl");
    assert.equal(await html.getAttribute("class"),"light");
    await page.addScriptTag({path:require.resolve("axe-core/axe.min.js")});
    for (const s of await page.locator("summary").all()) await s.press("Enter");
    for (const width of [320,1280]) {
      await page.setViewportSize({width,height:800});
      for (const lang of ["ar","zh-Hans","ru","es","fr","en"]) {
        await page.selectOption("#language",lang);
        assert.equal(await html.getAttribute("lang"),lang);
        for (let i=0;i<2;i++) {
          await theme.click();
          assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),lang);
          const issues = await page.evaluate(async () => (await axe.run(document,{
            runOnly:["wcag2a","wcag2aa","wcag21aa","wcag22aa"]
          })).violations.map(v=>[v.id,v.nodes.map(n=>n.target)]));
          assert.deepEqual(issues,[]);
        }
      }
    }
    assert.match(await page.locator("#date").innerText(),/2.*2026/);
    assert.match(await page.locator("h3 time").innerText(),/1.*2026/);
  } finally { await browser.close(); }
})();

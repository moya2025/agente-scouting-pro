import asyncio, sys, os, tempfile
from playwright.async_api import async_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else str(__import__("pathlib").Path(__file__).resolve().parents[2]/"videoanalisis-scouting"/"assets"/"codificador")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        pg = await b.new_page(viewport={"width":1500,"height":1000}, accept_downloads=True)
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type=="error" and errs.append(m.text))
        await pg.goto("file://"+BASE+"/CODIFICADOR.html")
        await pg.click("#dlg_help button.gold")
        await pg.fill("#m_partido","Prueba FC – Ejemplo CF"); await pg.fill("#m_local","Prueba FC"); await pg.fill("#m_visit","Ejemplo CF")
        await pg.fill("#m_comp","Liga de prueba")
        # plantillas
        await pg.click("#b_config")
        await pg.fill("#cfg_pl","3 Salaverri\n10 Pérez\n4 Gómez"); await pg.fill("#cfg_pv","9 Rival Uno")
        await pg.click("#cfg_ok")
        await pg.set_input_files("#f_video", BASE+"/ejemplo/partido_prueba.mp4")
        await pg.wait_for_function("document.querySelector('#v').readyState>=1")
        # inicio 1a parte a los 5 s, 2a parte a 120 s
        await pg.evaluate("v.currentTime=5"); await pg.wait_for_timeout(300); await pg.click("#c_k1")
        await pg.evaluate("v.currentTime=120"); await pg.wait_for_timeout(300); await pg.click("#c_k2")
        # evento manual: jugador 6, signo +, zona, tecla A a los 40 s
        await pg.select_option("#sel_jug", "3|Salaverri")
        await pg.evaluate("v.currentTime=40"); await pg.wait_for_timeout(300)
        box = await pg.query_selector("#pitch"); bb = await box.bounding_box()
        await pg.mouse.click(bb["x"]+bb["width"]*0.8, bb["y"]+bb["height"]*0.2)
        await pg.keyboard.press("a")
        await pg.keyboard.press("x")  # signo −
        await pg.evaluate("v.currentTime=140"); await pg.wait_for_timeout(300)
        await pg.keyboard.press("s")
        pg.once("dialog", lambda d: asyncio.ensure_future(d.accept("pase entre líneas | Creación")))
        await pg.evaluate("v.currentTime=60"); await pg.wait_for_timeout(300)
        await pg.keyboard.press("m"); await pg.wait_for_timeout(400)
        libre = await pg.evaluate("S.ev.filter(e=>e.etiqueta==='PASE ENTRE LÍNEAS').map(e=>e.fase+'@'+Math.round(e.tc_evento))")
        print("marca libre:", libre)
        if libre != ["Creación@60"]: print("ERROR marca libre"); errs.append("marca libre")
        n = await pg.evaluate("S.ev.length"); print("eventos manuales:", n)
        ev = await pg.evaluate("S.ev.map(e=>[e.etiqueta,e.signo,e.jugador,e.zona,e.tc_inicio,e.tc_fin,minutoJuego(e.tc_evento).txt])"); print(ev)
        # importar propuestas IA
        await pg.set_input_files("#f_csv", BASE+"/ejemplo/propuestas_ia_ejemplo.csv")
        await pg.wait_for_timeout(500)
        print("total tras importar:", await pg.evaluate("S.ev.length"), "pendientes:", await pg.evaluate("S.ev.filter(e=>e.estado==='pendiente').length"))
        # revisión: N, Intro (acepta), N, cambia etiqueta y Intro (corregido), N, Supr (rechaza)
        await pg.keyboard.press("n"); await pg.wait_for_timeout(200); await pg.keyboard.press("Enter")
        await pg.wait_for_timeout(200)
        await pg.select_option("#ed_etq", "REPLIEGUE"); await pg.click("#tl", position={"x":2,"y":2}) if False else None
        await pg.evaluate("document.activeElement.blur()")
        await pg.keyboard.press("Enter"); await pg.wait_for_timeout(200)
        await pg.keyboard.press("Delete"); await pg.wait_for_timeout(200)
        est = await pg.evaluate("S.ev.filter(e=>e.origen==='ia').map(e=>e.etiqueta_ia+'→'+e.etiqueta+':'+e.estado)"); print(est)
        print("metricas:", await pg.inner_text("#metricas"))
        # aceptar el resto
        for _ in range(5):
            await pg.keyboard.press("n"); await pg.wait_for_timeout(100); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(100)
        # filtro y playlist
        await pg.select_option("#fl_fase","Defensa"); print("filtrados Defensa:", await pg.inner_text("#fl_n"))
        await pg.select_option("#fl_fase","")
        await pg.evaluate("v.pause()")
        await pg.screenshot(path=os.path.join(tempfile.gettempdir(),"captura_codificador.png"), full_page=True)
        async with pg.expect_download() as d:
            await pg.click("#b_export")
        dl = await d.value; await dl.save_as(os.path.join(tempfile.gettempdir(),"eventos_test.csv"))
        # persistencia
        await pg.reload(); await pg.wait_for_timeout(300)
        print("tras recargar:", await pg.evaluate("S.ev.length"))
        print("ERRORES:", errs)
        if errs: sys.exit(1)
        await b.close()
asyncio.run(main())

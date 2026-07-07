import asyncio
import sys
from playwright.async_api import async_playwright

# Forzar salida en UTF-8 en consolas Windows para evitar errores con emojis y tildes
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

async def chat_loop(page):
    print("\n" + "="*70)
    print("🤖 ¡CONECTADO CON ÉXITO A GEMINI WEB EN MODO INVITADO!")
    print("Puedes escribir tus mensajes aquí. Escribe 'salir' o 'exit' para terminar.")
    print("="*70 + "\n")

    textbox_selector = "div[role='textbox']"
    message_selector = "message-content"

    while True:
        try:
            # Ejecutamos input() en un ejecutor para no bloquear el bucle de eventos asíncrono
            loop = asyncio.get_event_loop()
            prompt = await loop.run_in_executor(None, input, "\nTú 👤: ")
            prompt = prompt.strip()
            
            if not prompt:
                continue
            if prompt.lower() in ["salir", "exit", "quit"]:
                print("¡Hasta luego!")
                break
            
            print("Gemini 🤖: Pensando...", end="\r")
            
            # Obtener la cantidad inicial de mensajes antes de enviar
            initial_count = await page.locator(message_selector).count()
            
            # Escribir y enviar el prompt
            textbox = page.locator(textbox_selector)
            await textbox.click()
            await textbox.fill(prompt)
            await page.keyboard.press("Enter")
            
            # Esperar a que aparezca el nuevo contenedor de mensaje de respuesta
            target_count = initial_count + 1
            while True:
                current_count = await page.locator(message_selector).count()
                if current_count >= target_count:
                    break
                await asyncio.sleep(0.1)
            
            # Limpiar la línea de "Pensando..." y preparar para el streaming
            print(" " * 30, end="\r")
            print("Gemini 🤖: ", end="", flush=True)
            
            printed_len = 0
            no_change_count = 0
            
            # Bucle de streaming en tiempo real
            while True:
                await asyncio.sleep(0.1)
                current_text = (await page.locator(message_selector).last.inner_text()).strip()
                
                if len(current_text) > printed_len:
                    new_chunk = current_text[printed_len:]
                    print(new_chunk, end="", flush=True)
                    printed_len = len(current_text)
                    no_change_count = 0
                else:
                    if printed_len > 0:
                        no_change_count += 1
                        # 1.2 segundos sin cambios = terminación del streaming
                        if no_change_count > 12:
                            break
                    else:
                        no_change_count += 1
                        if no_change_count > 150:  # 15 segundos de timeout para el primer token
                            print("[Timeout esperando respuesta]")
                            break
            print()  # Salto de línea final al terminar la respuesta
            
        except KeyboardInterrupt:
            print("\n¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n[Error durante la comunicación]: {e}")
            break


async def main():
    print("[System] Iniciando sesión de invitado de Gemini en segundo plano...")
    
    async with async_playwright() as p:
        # Carpeta para caché y sesión de invitado temporal (acelera cargas posteriores)
        user_data_dir = "./browser_session"
        
        # Lanzar Chromium en segundo plano (headless=True)
        # Intentamos usar el canal de Chrome local para mayor compatibilidad
        try:
            context = await p.chromium.launch_persistent_context(
                user_data_dir,
                headless=True,
                channel="chrome",
                args=["--disable-blink-features=AutomationControlled"]
            )
        except Exception:
            context = await p.chromium.launch_persistent_context(
                user_data_dir,
                headless=True,
                args=["--disable-blink-features=AutomationControlled"]
            )

        page = context.pages[0] if context.pages else await context.new_page()
        
        try:
            await page.goto("https://gemini.google.com/app", wait_until="networkidle", timeout=60000)
            
            # Esperar a que el cuadro de texto del prompt esté disponible
            textbox = page.locator("div[role='textbox']")
            await textbox.wait_for(state="attached", timeout=20000)
        except Exception as e:
            print(f"\n[Error] No se pudo conectar con la interfaz de Gemini: {e}")
            print("[System] Asegúrate de tener conexión a internet estable e inténtalo de nuevo.")
            await context.close()
            sys.exit(1)
            
        await chat_loop(page)
        await context.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n¡Hasta luego!")
        sys.exit(0)

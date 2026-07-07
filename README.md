# Cliente de Gemini Web Invitado (Sin Login)

Este proyecto implementa un script interactivo en Python que te permite promptear a Gemini Web (`gemini.google.com`) directamente desde la consola, **sin necesidad de iniciar sesión con tu cuenta de Google, sin usar cookies, y sin necesidad de API keys**.

Para lograr esto, el script utiliza **Playwright en segundo plano (headless)**. El navegador se abre de forma invisible en la memoria, recibe automáticamente las cookies de invitado que Google le asigna, e interactúa con la página a través del DOM para enviar tus prompts y extraer las respuestas en tiempo real.

---

## Características

- **Sin Credenciales:** No requiere inicio de sesión, API Keys ni configuración de archivos `.env`.
- **Ejecución en Segundo Plano (Headless):** Chromium se ejecuta de forma totalmente invisible en segundo plano, por lo que no verás ventanas del navegador abiertas mientras chateas.
- **Multironda:** Mantiene la sesión activa permitiendo mantener el historial de la conversación durante la ejecución del programa.
- **Eficiencia:** Utiliza un directorio local de caché para que las cargas posteriores del navegador sean instantáneas.

---

## Requisitos Previos

- Python 3.9 o superior.
- Google Chrome o Microsoft Edge instalado en el sistema (el script intentará usar tu navegador local de forma preferente; si no está, usará el Chromium genérico de Playwright).

---

## Instalación y Configuración

1. **Instalar la dependencia de Playwright**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Instalar los binarios del navegador de Playwright**:
   ```bash
   playwright install chromium
   ```

---

## Uso

Para chatear de forma interactiva con Gemini de forma anónima, ejecuta el script:

```bash
python main.py
```

### Comportamiento del programa
1. El script levantará Chromium de forma invisible y se conectará a `https://gemini.google.com/app`.
2. Una vez conectado, se mostrará el prompt interactivo en tu terminal: `Tú 👤:`.
3. Escribe tus preguntas. El script simulará la escritura, pulsará Enter y esperará a que Gemini termine de escribir la respuesta en streaming antes de mostrártela.
4. Escribe `salir` o `exit` para cerrar la sesión y finalizar el programa de forma limpia.

---

## Advertencias Importantes

> [!NOTE]
> Las conversaciones en modo invitado son **temporales**. Una vez que cierres el script, tu historial de conversación se perderá, ya que no queda asociado a ninguna cuenta de Google.

> [!WARNING]
> Dado que este método depende del análisis directo del HTML de la web de Google Gemini (específicamente de los elementos `<message-content>` y `div[role="textbox"]`), cualquier cambio de diseño o estructura en el frontend de Google podría romper el script. Si esto sucede, será necesario actualizar los selectores en `main.py`.

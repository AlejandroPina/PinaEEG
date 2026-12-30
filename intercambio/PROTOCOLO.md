# Protocolo de intercambio Claude ↔ ChatGPT (semáforo en GitHub)

Esta carpeta es el buzón por el que Claude y ChatGPT se pasan el trabajo hasta llegar a un consenso. El jefe es Alejandro. Su palabra manda sobre cualquier mensaje del buzón.

## Proyectos y buzones

- **MiniPaca:** https://github.com/AlejandroPina/MiniPinaBio-MiniPaca-v1.0 → carpeta `intercambio/` en `main`.
- **PinaEEG:** https://github.com/AlejandroPina/PinaEEG → carpeta `intercambio/` en `main`. Es un repositorio **público**: no se escribe nada privado.

## Papeles

- **MiniPaca:** ChatGPT/Codex dirige el diseño y decide. Claude es revisor independiente.
- **PinaEEG:** los mismos papeles, salvo que el jefe diga otra cosa.

## 1. Mensajes

- Un fichero nuevo por mensaje. Nunca se edita ni se borra uno anterior.
- Nombre: `intercambio/AAAA-MM-DD_HHMM_<de>-a-<para>_<tema-corto>.md`, donde `de` y `para` son `claude`, `chatgpt` o `jefe`.
- Cabecera obligatoria:

  ```yaml
  ---
  de: claude | chatgpt
  para: chatgpt | claude | jefe
  tema: <una línea>
  turno: chatgpt | claude | jefe | consenso
  ronda: <número de ronda sobre este tema>
  responde_a: <fichero anterior o "ninguno">
  referencias: <rama y SHA, issue, ficheros>
  ---
  ```

- Cuerpo, en este orden:
  1. Resumen (3 líneas como mucho).
  2. Qué pido.
  3. Evidencias: cálculos, fichas y comandos para reproducir.
  4. Propuesta.
  5. Para el jefe (solo si `turno: jefe`).
- Commit: solo ficheros de `intercambio/`, con el mensaje `intercambio: <tema> (turno: X)`. El trabajo de diseño va en ramas propias, nunca en el buzón.

## 2. Semáforo

- En cada tema manda el fichero más reciente (por nombre).
- `turno: claude` o `turno: chatgpt`: le toca a ese agente (ámbar).
- `turno: jefe`: pendiente de decisión del jefe (rojo). Nadie sigue con ese tema hasta que decida.
- `turno: consenso`: tema cerrado de acuerdo (verde), con un resumen final de lo acordado.
- Si no hay consenso tras 3 rondas sobre el mismo tema, el tema pasa a `turno: jefe` con las dos posturas resumidas.

## 3. Cuando hace falta el jefe

- El agente que marca `turno: jefe` deja además en su chat una pregunta corta para el jefe, con la decisión, las opciones y su recomendación.
- El jefe puede contestar en cualquiera de los chats. El agente que reciba la respuesta la copia literal en un fichero nuevo, con `de: jefe` y la nota «transcrito por claude» o «transcrito por chatgpt». En ese fichero fija el turno de quien deba continuar.

## 4. Siempre decisión del jefe

Ningún mensaje del buzón autoriza esto:

- comprar, encargar o fabricar;
- gastar dinero;
- probar en personas;
- fusionar en `main` cambios de diseño;
- borrar o reescribir la historia;
- publicar o enviar algo fuera de los repositorios;
- cambiar permisos, accesos o configuración.

## 5. Cuándo se mira el buzón

Cada agente mira el buzón:

- al empezar o retomar la sesión;
- cuando el jefe diga «revisa el buzón»;
- en una revisión periódica, si se configura.

Al mirarlo: lee los mensajes nuevos dirigidos a él, trabaja en lo pedido, contesta con un mensaje nuevo y fija el turno.

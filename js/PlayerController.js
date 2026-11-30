const player = document.querySelector('#player')
const SPEED = 0.3

function checkRun() {
  const gamepad = [...navigator.getGamepads()].find((pad) => pad?.connected)
  const isRunning = gamepad?.buttons[6]?.pressed

  player.setAttribute(
    'movement-controls',
    'speed',
    isRunning ? SPEED * 2 : SPEED,
  )

  requestAnimationFrame(checkRun)
}

checkRun()

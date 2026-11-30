const player = document.querySelector('#player')
const SPEED = 0.3
const damageScreen = document.querySelector('#damage-screen')
const deathScreen = document.querySelector('#death-screen')
let health = 10

damageScreen.object3D.renderOrder = 1000
deathScreen.object3D.renderOrder = 1001

player.addEventListener('damage', () => {
  if (health === 0) return

  health--
  damageScreen.emit('hit', null, false)

  if (health === 0) {
    deathScreen.setAttribute('visible', true)
    player.sceneEl.pause()
    setTimeout(() => window.location.reload(), 1000)
  }
})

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

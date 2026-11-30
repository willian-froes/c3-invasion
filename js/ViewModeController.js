let isVREnabled = false

function checkVRMode() {
  const gamepad = navigator.getGamepads()[0]
  const isVRButtonPressed = gamepad?.buttons[8]?.pressed

  if (isVRButtonPressed && !isVREnabled) {
    const scene = document.querySelector('a-scene')
    scene.is('vr-mode') ? scene.exitVR() : scene.enterVR()
  }

  isVREnabled = isVRButtonPressed
  requestAnimationFrame(checkVRMode)
}

checkVRMode()

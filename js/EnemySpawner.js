AFRAME.registerComponent('enemy-spawner', {
  init() {
    this.player = document.querySelector('#player [camera]').object3D
    this.target = new AFRAME.THREE.Vector3()
    this.worldTarget = new AFRAME.THREE.Vector3()
    this.elapsed = 0
    this.interval = 3000 + Math.random() * 2000
  },

  tick(time, delta = 0) {
    this.player.getWorldPosition(this.worldTarget)
    this.worldTarget.y -= 0.6
    this.el.object3D.worldToLocal(this.target.copy(this.worldTarget))
    const step = (8 * delta) / 1000

    for (const enemy of [...this.el.children]) {
      const position = enemy.object3D.position
      const distance = position.distanceTo(this.target)

      if (distance <= 0.8 + step) {
        enemy.remove()
        document.querySelector('#player').emit('damage')
        if (!this.el.sceneEl.isPlaying) return
      } else {
        position.lerp(this.target, step / distance)
        enemy.object3D.lookAt(this.worldTarget)
      }
    }

    this.elapsed = this.el.childElementCount < 5 ? this.elapsed + delta : 0

    if (this.elapsed >= this.interval) {
      this.elapsed = 0
      this.interval = 3000 + Math.random() * 2000
      const enemy = document.createElement('a-entity')
      const colors = ['red', 'green', 'blue']
      const color = colors[Math.floor(Math.random() * colors.length)]
      enemy.setAttribute('gltf-model', `#alien-${color}`)
      this.el.appendChild(enemy)
      enemy.object3D.lookAt(this.worldTarget)
    }
  },
})

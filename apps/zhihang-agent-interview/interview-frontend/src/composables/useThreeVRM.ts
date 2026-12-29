import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin, VRM } from '@pixiv/three-vrm'
import { ref } from 'vue'
import { useInterviewStore } from '../store/interviewStore'

// 【新增】为每个模型量身定制的“档案配置表”
const modelConfigs: Record<string, any> = {
  // 大厨面试官 (偏矮，标准坐标)
  'interviewer.vrm': {
    camY: 1.0,     // 相机高度
    camZ: 2.5,     // 相机远近 (Z轴)
    lookY: 1.0,    // 镜头瞄准的高度
    rotY: Math.PI, // 转身角度 (180度面向镜头)
    armZ: 1.0      // 胳膊下垂角度
  },
  // 1 号面试官 (背对着镜头，需要转正)
  'interviewer1.vrm': {
    camY: 1.4,
    camZ: 2.2,
    lookY: 1.3,
    rotY: 0,       // 【关键修复】模型建反了，所以转 0 度才是正脸
    armZ: -1.2
  },
  // 2 号面试官 (绿头发，偏瘦高)
  'interviewer2.vrm': {
    camY: 1.35,
    camZ: 2.2,
    lookY: 1.3,
    rotY: Math.PI,
    armZ: 1.2
  },
  // 3 号面试官 (小白裙)
  'interviewer3.vrm': {
    camY: 1.45,
    camZ: 2.4,
    lookY: 1.4,
    rotY: Math.PI,
    armZ: 1.2
  }
}

export function useThreeVRM() {
  const isLoading = ref(true)
  let currentVRM: VRM | null = null
  let renderer: THREE.WebGLRenderer | null = null
  let animationFrameId: number | null = null
  // 记录当前模型的专属配置，供动画循环使用
  let currentConfig: any = null

  // 眼神、呼吸与眨眼微动作状态变量
  let mouseX = 0
  let mouseY = 0
  let handleMouseMove: ((e: MouseEvent) => void) | null = null

  let nextBlinkTimeSec = 0
  let isBlinking = false
  let blinkStartTime = 0
  const blinkDuration = 0.12 // 眨眼时常 120ms

  let targetBrownianX = 0
  let targetBrownianY = 0
  let currentBrownianX = 0
  let currentBrownianY = 0
  let lastBrownianUpdateTime = 0

  // 🎯 新增：全身随机微动系统（模拟真实人类的无意识小动作）
  let lastMicroMoveTime = 0
  let microMoveInterval = 4.0 + Math.random() * 3.0  // 每4-7秒触发一次微动
  let microMovePhase = 0  // 当前微动阶段：0=无, 1=耸肩, 2=转头, 3=伸懒腰
  let microMoveProgress = 0  // 微动进度 0-1
  const microMoveDuration = 1.5  // 微动持续时间1.5秒

  const initScene = (canvas: HTMLCanvasElement, modelUrl: string) => {
    isLoading.value = true

    // 监听鼠标指针移动
    handleMouseMove = (e: MouseEvent) => {
      mouseX = (e.clientX / window.innerWidth) * 2 - 1
      mouseY = -(e.clientY / window.innerHeight) * 2 + 1
    }
    window.addEventListener('mousemove', handleMouseMove)

    // 提取文件名，用于匹配配置 (例如从 '/models/interviewer1.vrm' 中提取 'interviewer1.vrm')
    const fileName = modelUrl.split('/').pop() || 'interviewer.vrm'
    // 如果找不到配置，就用大厨的作为默认配置
    currentConfig = modelConfigs[fileName] || modelConfigs['interviewer.vrm']

    // 1. 初始化场景与相机 (应用专属配置)
    const scene = new THREE.Scene()
    const camera = new THREE.PerspectiveCamera(30, canvas.clientWidth / canvas.clientHeight, 0.1, 20)

    // 【应用配置】设置专属相机位置和瞄准点
    camera.position.set(0, currentConfig.camY, currentConfig.camZ)
    camera.lookAt(new THREE.Vector3(0, currentConfig.lookY, 0))

    // 2. 初始化渲染器
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true })
    renderer.setSize(canvas.clientWidth, canvas.clientHeight)
    renderer.setPixelRatio(window.devicePixelRatio)

    // 3. 打光 (让模型看起来更立体明亮)
    const light = new THREE.DirectionalLight(0xffffff, Math.PI * 1.2)
    light.position.set(1, 1, 1).normalize()
    scene.add(light)
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6)
    scene.add(ambientLight)

    // 4. 加载 VRM 模型
    const loader = new GLTFLoader()
    loader.register((parser) => new VRMLoaderPlugin(parser))

    loader.load(
      modelUrl,
      (gltf) => {
        const vrm = gltf.userData.vrm
        currentVRM = vrm
        scene.add(vrm.scene)

        // 【应用配置】解决 1 号背对镜头的问题
        vrm.scene.rotation.y = currentConfig.rotY

        console.log(`--- ${fileName} 加载成功，已应用专属坐标配置 ---`)
        isLoading.value = false
      },
      () => {},
      (error) => {
        console.error('加载模型失败:', error)
        isLoading.value = false
      }
    )

    const store = useInterviewStore()

    // 5. 渲染循环：注入生命力
    let previousTime = performance.now()
    const animate = () => {
      animationFrameId = requestAnimationFrame(animate)

      const currentTime = performance.now()
      const deltaTime = (currentTime - previousTime) / 1000
      previousTime = currentTime

      if (currentVRM) {
        const timeSec = currentTime / 1000

        // 每隔 1.5 秒更新一次眼球布朗游走偏差目标值 (模拟眼部细小微动漂移)
        if (timeSec - lastBrownianUpdateTime > 1.5) {
          targetBrownianX = (Math.random() - 0.5) * 0.04
          targetBrownianY = (Math.random() - 0.5) * 0.03
          lastBrownianUpdateTime = timeSec
        }
        // 缓动平滑逼近目标值
        currentBrownianX += (targetBrownianX - currentBrownianX) * 0.05
        currentBrownianY += (targetBrownianY - currentBrownianY) * 0.05

        // 🎯 全身随机微动系统（模拟真实人类的无意识小动作）
        let microMoveOffsetX = 0
        let microMoveOffsetY = 0
        let microMoveOffsetZ = 0
        
        if (timeSec - lastMicroMoveTime > microMoveInterval && microMovePhase === 0) {
          // 触发新的微动
          microMovePhase = Math.floor(Math.random() * 3) + 1  // 1, 2, 或 3
          microMoveProgress = 0
          lastMicroMoveTime = timeSec
          microMoveInterval = 4.0 + Math.random() * 3.0  // 下次微动间隔4-7秒
          console.log(`🎭 触发微动动作 #${microMovePhase}`)
        }
        
        // 处理正在进行的微动
        if (microMovePhase > 0) {
          microMoveProgress += deltaTime / microMoveDuration
          
          if (microMoveProgress >= 1.0) {
            // 微动结束，重置
            microMovePhase = 0
            microMoveProgress = 0
          } else {
            // 使用缓入缓出函数让动作更自然
            const t = microMoveProgress < 0.5 
              ? 2 * microMoveProgress * microMoveProgress 
              : 1 - Math.pow(-2 * microMoveProgress + 2, 2) / 2
            
            // 根据微动类型应用不同的偏移
            if (microMovePhase === 1) {
              // 耸肩动作
              microMoveOffsetY = Math.sin(t * Math.PI) * 0.03
            } else if (microMovePhase === 2) {
              // 转头动作
              microMoveOffsetX = Math.sin(t * Math.PI) * 0.04
            } else if (microMovePhase === 3) {
              // 伸懒腰/舒展动作
              microMoveOffsetY = Math.sin(t * Math.PI) * 0.02
              microMoveOffsetZ = Math.sin(t * Math.PI) * 0.015
            }
          }
        }

        // 骨骼动作与视线同步
        if (currentVRM.humanoid) {
          const spine = currentVRM.humanoid.getNormalizedBoneNode('spine')
          const chest = currentVRM.humanoid.getNormalizedBoneNode('chest')
          const head = currentVRM.humanoid.getNormalizedBoneNode('head')
          const leftArm = currentVRM.humanoid.getNormalizedBoneNode('leftUpperArm')
          const rightArm = currentVRM.humanoid.getNormalizedBoneNode('rightUpperArm')
          const leftEye = currentVRM.humanoid.getNormalizedBoneNode('leftEye')
          const rightEye = currentVRM.humanoid.getNormalizedBoneNode('rightEye')

          // 1. 聆听状态 (Candidate Speaking) -> 身体略微前倾，头部有规律微点头，视线保持注视
          if (store.isCandidateSpeaking) {
            // 🎯 增强的聆听姿态：更明显的专注表现
            const noddingFreq = timeSec * 3.5  // 点头频率
            const breathingFreq = timeSec * 1.8
            
            // 身体微微前倾 + 呼吸动作 + 微动叠加
            if (spine) {
              spine.rotation.x = 0.08 + Math.sin(breathingFreq) * 0.015 + microMoveOffsetY * 0.5  // 前倾角度增加
              spine.rotation.y = Math.sin(timeSec * 0.4) * 0.015 + microMoveOffsetX * 0.3  // 轻微左右摇摆表示在听
            }
            
            if (chest) {
              chest.rotation.x = 0.04 + Math.sin(breathingFreq) * 0.01 + microMoveOffsetY * 0.3
            }
            
            //  头部有规律地轻微点头（专注点头反馈）+ 自然微动 + 微动叠加
            if (head) {
              head.rotation.x = 0.05 + Math.sin(noddingFreq) * 0.025 + microMoveOffsetY * 0.4  // 点头幅度增大
              head.rotation.y = Math.sin(timeSec * 0.6) * 0.015 + microMoveOffsetX * 0.5  // 轻微转头
              head.rotation.z = Math.sin(timeSec * 0.8) * 0.008 + microMoveOffsetZ * 0.3  // 侧头微动
            }
            
            //  手臂呼吸摆动开合补偿 + 微动叠加
            const armBreath = Math.sin(breathingFreq) * 0.02
            if (leftArm) leftArm.rotation.z = currentConfig.armZ + armBreath + microMoveOffsetZ * 0.2
            if (rightArm) rightArm.rotation.z = -currentConfig.armZ - armBreath - microMoveOffsetZ * 0.2
            
            // 👀 眼神追踪：更强的跟随效果 + 布朗随机眼动偏移
            if (leftEye) {
              leftEye.rotation.x = -mouseY * 0.07 + currentBrownianY * 2.5
              leftEye.rotation.y = mouseX * 0.09 + currentBrownianX * 2.5
            }
            if (rightEye) {
              rightEye.rotation.x = -mouseY * 0.07 + currentBrownianY * 2.5
              rightEye.rotation.y = mouseX * 0.09 + currentBrownianX * 2.5
            }
          } 
          // 2. 思考状态 (Agent Thinking) -> 身体微侧放松，视线逃逸看向斜右上方
          else if (store.isAgentThinking) {
            const thinkingFreq = timeSec * 1.2
            
            if (spine) {
              spine.rotation.x = Math.sin(thinkingFreq) * 0.015 + microMoveOffsetY * 0.3  // 呼吸动作 + 微动
              spine.rotation.y = 0.04 + microMoveOffsetX * 0.2  // 微微侧身（思考姿态）+ 微动
            }
            
            if (chest) {
              chest.rotation.x = Math.sin(thinkingFreq) * 0.01 + microMoveOffsetY * 0.2
            }
            
            // 🧠 增强的思考姿态：更明显的头部动作 + 微动叠加
            if (head) {
              head.rotation.x = -0.03 + Math.sin(thinkingFreq) * 0.01 + microMoveOffsetY * 0.3  // 头微抬（思考状）
              head.rotation.y = -0.08 + microMoveOffsetX * 0.4  // 头微转
              head.rotation.z = -0.04 + microMoveOffsetZ * 0.3  // 头微偏
            }
            
            // 👁️ 视线逃逸到斜上方 (经典思考姿势) + 微动
            const eyeDrift = Math.sin(timeSec * 0.8) * 0.02
            if (leftEye) {
              leftEye.rotation.x = -0.12 + eyeDrift
              leftEye.rotation.y = -0.18 + eyeDrift * 0.5
            }
            if (rightEye) {
              rightEye.rotation.x = -0.12 + eyeDrift
              rightEye.rotation.y = -0.18 + eyeDrift * 0.5
            }
            
            // 手臂自然下垂摆动
            const armSwing = Math.sin(thinkingFreq) * 0.015
            if (leftArm) leftArm.rotation.z = currentConfig.armZ + armSwing
            if (rightArm) rightArm.rotation.z = -currentConfig.armZ - armSwing
          } 
          // 3. 常规待机呼吸状态 (Idle Mode) - 增强版，让面试官更有生命力
          else {
            // 🌟 增强的呼吸动作：更大的振幅和复合频率，模拟真实人类的自然呼吸
            const breathBase = Math.sin(timeSec * 1.5) * 0.025  // 基础呼吸 ~14次/分钟
            const breathMicro = Math.sin(timeSec * 2.8) * 0.008 // 微呼吸叠加
            
            if (spine) {
              spine.rotation.x = breathBase + breathMicro
              spine.rotation.y = Math.sin(timeSec * 0.3) * 0.02  // 身体轻微左右摇摆
            }
            
            if (chest) {
              chest.rotation.x = breathBase * 0.7 + breathMicro * 0.5
            }
            
            // 🎯 增强的头部动作：更自然的头部微动，包括点头和侧倾
            if (head) {
              head.rotation.x = Math.sin(timeSec * 1.2) * 0.015  // 前后微点头
              head.rotation.y = Math.sin(timeSec * 0.4) * 0.025  // 左右转头
              head.rotation.z = Math.sin(timeSec * 0.6) * 0.01   // 侧头微动
            }
            
            // 💪 增强的手臂动作：自然的呼吸摆臂
            const armSwing = Math.sin(timeSec * 1.5) * 0.025
            if (leftArm) leftArm.rotation.z = currentConfig.armZ + armSwing
            if (rightArm) rightArm.rotation.z = -currentConfig.armZ - armSwing
            
            // 👀 增强的眼神追踪：更明显的跟随效果 + 布朗随机眼动偏移
            const eyeFollowIntensity = 0.06  // 增加跟随强度
            if (leftEye) {
              leftEye.rotation.x = -mouseY * eyeFollowIntensity + currentBrownianY * 2
              leftEye.rotation.y = mouseX * eyeFollowIntensity * 1.2 + currentBrownianX * 2
            }
            if (rightEye) {
              rightEye.rotation.x = -mouseY * eyeFollowIntensity + currentBrownianY * 2
              rightEye.rotation.y = mouseX * eyeFollowIntensity * 1.2 + currentBrownianX * 2
            }
          }
        }

        // 面部表情同步 (Expressions Manager)
        if (currentVRM.expressionManager) {
          let blinkValue = 0

          // 生理随机眨眼计时器初始化
          if (nextBlinkTimeSec === 0) {
            nextBlinkTimeSec = timeSec + 3.0 + Math.random() * 3.0
          }

          if (!isBlinking) {
            if (timeSec > nextBlinkTimeSec) {
              isBlinking = true
              blinkStartTime = timeSec
            }
          } else {
            const elapsed = timeSec - blinkStartTime
            if (elapsed < blinkDuration) {
              blinkValue = 1.0 // 闭眼
            } else {
              isBlinking = false
              blinkValue = 0.0 // 睁眼
              // 眨眼结束后，重新计算下一次随机眨眼的时间 (常规 3~7 秒随机，思考中 1.5~3.5 秒随机)
              const baseDelay = store.isAgentThinking ? 1.5 : 3.0
              const randomRange = store.isAgentThinking ? 2.0 : 4.0
              nextBlinkTimeSec = timeSec + baseDelay + Math.random() * randomRange
            }
          }
          currentVRM.expressionManager.setValue('blink', blinkValue)

          // 思考状态：抿嘴 (结合 relaxed 和 sad 表情)
          if (store.isAgentThinking) {
            currentVRM.expressionManager.setValue('relaxed', 0.45)
            currentVRM.expressionManager.setValue('sad', 0.15)
            try {
              currentVRM.expressionManager.setValue('thought', 0.5)
            } catch (e) {}
          } else {
            currentVRM.expressionManager.setValue('relaxed', 0)
            currentVRM.expressionManager.setValue('sad', 0)
            try {
              currentVRM.expressionManager.setValue('thought', 0)
            } catch (e) {}
          }

          // 说话口形张合同步
          if (store.isAgentSpeaking) {
            const amplifiedMouth = Math.min(store.mouthOpenValue * 3.0, 1.0)
            currentVRM.expressionManager.setValue('aa', amplifiedMouth)
          } else {
            currentVRM.expressionManager.setValue('aa', 0)
          }
        }

        currentVRM.update(deltaTime)
      }

      if (renderer) {
        renderer.render(scene, camera)
      }
    }
    animate()
  }

  const disposeScene = () => {
    if (animationFrameId !== null) cancelAnimationFrame(animationFrameId)
    if (renderer) renderer.dispose()
    if (handleMouseMove) {
      window.removeEventListener('mousemove', handleMouseMove)
      handleMouseMove = null
    }
  }

  return { initScene, disposeScene, isLoading }
}
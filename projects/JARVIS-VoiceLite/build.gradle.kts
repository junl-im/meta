import java.util.Base64
plugins {
  id("com.android.application") version "8.9.2"
  id("org.jetbrains.kotlin.android") version "2.3.0"
}

// Fixed debug signing so test builds install over each other without
// uninstalling. Personal test key only; rotate before any public release.
val jarvisKeystore = layout.buildDirectory.file("jarvis-debug.keystore").get().asFile
if (!jarvisKeystore.exists()) {
    jarvisKeystore.parentFile.mkdirs()
    val encoded =
        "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" +
        "yBdbGqPSAgIIAA==" 
    jarvisKeystore.writeBytes(Base64.getDecoder().decode(encoded))
}

android {
  namespace = "dev.jarvis.voicelite"
  compileSdk = 35
  defaultConfig {
    applicationId = "dev.jarvis.voicelite"
    minSdk = 31
    targetSdk = 35
    versionCode = 37
    versionName = "1.7.22"
  }
  signingConfigs {
    getByName("debug") {
      storeFile = jarvisKeystore
      storePassword = "gomfox-jarvis"
      keyAlias = "jarvis"
      keyPassword = "gomfox-jarvis"
      storeType = "PKCS12"
    }
  }
  compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
}
kotlin { jvmToolchain(17) }

dependencies {
  implementation("com.google.mlkit:genai-prompt:1.0.0")
  implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.10.2")
  implementation("com.google.ai.edge.litertlm:litertlm-android:0.16.1")
  implementation("com.nimbusds:nimbus-jose-jwt:10.3")
  testImplementation("junit:junit:4.13.2")
  testImplementation("org.json:json:20240303")
}

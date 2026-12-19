plugins {
  id("com.android.application") version "8.9.2"
  id("org.jetbrains.kotlin.android") version "2.1.20"
}
android {
  namespace = "dev.jarvis.voicelite"
  compileSdk = 35
  defaultConfig {
    applicationId = "dev.jarvis.voicelite"
    minSdk = 31
    targetSdk = 35
    versionCode = 3
    versionName = "0.4.1"
  }
  compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
}
kotlin { jvmToolchain(17) }

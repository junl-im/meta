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
    versionCode = 7
    versionName = "0.8.0"
  }
  compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
}
kotlin { jvmToolchain(17) }

dependencies {
  testImplementation("junit:junit:4.13.2")
}

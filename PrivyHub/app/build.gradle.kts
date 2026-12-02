import java.security.MessageDigest

plugins {
    alias(libs.plugins.android.application)
}

// B238: the build names itself. versionName = the commit's short hash, "+dirty" when the tree is not clean (any
// change or untracked file `git status --porcelain` shows); versionCode = the commit count. Without git: "unknown"
// and 1. Shown on the Diagnostics screen; app_version in every session report and heartbeat.
fun gitOut(vararg args: String): String? =
    try {
        providers.exec {
            commandLine("git", *args)
            isIgnoreExitValue = true
        }.let { r -> if (r.result.get().exitValue == 0) r.standardOutput.asText.get().trim() else null }
    } catch (_: Exception) {
        null
    }

val gitHash: String? = gitOut("rev-parse", "--short=8", "HEAD")?.takeIf { it.isNotEmpty() }
val gitDirty: Boolean = (gitOut("status", "--porcelain") ?: "").isNotEmpty()
val gitCount: Int = gitOut("rev-list", "--count", "HEAD")?.toIntOrNull() ?: 1
val appVersionName: String = if (gitHash == null) "unknown" else gitHash + (if (gitDirty) "+dirty" else "")


android {

    namespace = "com.safeiot.privyhub"


    compileSdk {
        version = release(37)
    }


    defaultConfig {

        applicationId = "com.safeiot.privyhub"

        minSdk = 24

        targetSdk = 37

        versionCode = gitCount

        versionName = appVersionName

        testInstrumentationRunner =
            "androidx.test.runner.AndroidJUnitRunner"
    }


    buildTypes {

        release {

            optimization {
                enable = false
            }
        }
    }


    buildFeatures {

        buildConfig = true
    }


    compileOptions {

        sourceCompatibility =
            JavaVersion.VERSION_11

        targetCompatibility =
            JavaVersion.VERSION_11
    }
}


dependencies {

    implementation(
        "androidx.media3:media3-exoplayer:1.11.0"
    )

    implementation(
        "androidx.media3:media3-exoplayer-hls:1.11.0"
    )

    implementation(
        "androidx.media3:media3-ui:1.11.0"
    )

    implementation(
        libs.androidx.activity.ktx
    )

    implementation(
        libs.androidx.appcompat
    )

    implementation(
        libs.androidx.constraintlayout
    )

    implementation(
        libs.androidx.core.ktx
    )

    implementation(
        libs.material
    )


    testImplementation(
        libs.junit
    )


    androidTestImplementation(
        libs.androidx.espresso.core
    )

    androidTestImplementation(
        libs.androidx.junit
    )
}

// B287 / B288: the overlay library, only when the build is given one: -Pprivyhub.overlayAar=<path to privyoverlay.aar>.
// Absent = today: no library in the APK. Given: its sha256 must equal the pin in ../overlay/AAR_PIN, else the build stops.
val overlayAar: String? = providers.gradleProperty("privyhub.overlayAar").orNull
if (overlayAar != null) {
    val aar = file(overlayAar)
    val pin = rootProject.file("overlay/AAR_PIN").readLines().firstOrNull { it.isNotBlank() && !it.startsWith("#") }
        ?.trim()?.split(Regex("\\s+"))?.firstOrNull()
    val got = MessageDigest.getInstance("SHA-256").digest(aar.readBytes()).joinToString("") { "%02x".format(it) }
    if (pin == null || got != pin) {
        throw GradleException("overlay library: sha256 $got does not match the pin in overlay/AAR_PIN")
    }
    dependencies { implementation(files(aar)) }
}

package com.safeiot.privyhub.identity

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** B296: the Hub host that saved empty on 12-02. */
class B296HubHostFieldTest {
    @Test fun clearingASetHostTakesASecondSave() {
        assertEquals(HubHostField.Step.CONFIRM_CLEAR, HubHostField.step("hub.example-tailnet.ts.net", "", false))
        assertEquals(HubHostField.Step.CONFIRM_CLEAR, HubHostField.step("privyhub", "  ", false))
        assertEquals(HubHostField.Step.SAVE, HubHostField.step("privyhub", "", true))        // the second press
    }

    @Test fun everythingElseSavesAtOnce() {
        assertEquals(HubHostField.Step.SAVE, HubHostField.step("", "", false))               // empty stays empty
        assertEquals(HubHostField.Step.SAVE, HubHostField.step("hub.example-tailnet.ts.net", "privyhub", false))
        assertEquals(HubHostField.Step.SAVE, HubHostField.step("", "privyhub", false))
        assertEquals(HubHostField.Step.SAVE, HubHostField.step("privyhub", "privyhub", false))
    }

    @Test fun theFieldLeavesNothingComposing() {
        val noSuggestions = 0x00080000     // InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
        val uri = 0x00000010               // InputType.TYPE_TEXT_VARIATION_URI
        val text = 0x00000001              // InputType.TYPE_CLASS_TEXT
        assertEquals(text or uri or noSuggestions, HubHostField.INPUT_TYPE)
        val done = 0x00000006              // EditorInfo.IME_ACTION_DONE
        val noExtract = 0x10000000         // EditorInfo.IME_FLAG_NO_EXTRACT_UI
        assertEquals(done or noExtract, HubHostField.IME_OPTIONS)
    }

    /** The settings dialog uses both, and the check comes before anything is saved. */
    @Test fun theDialogUsesThemBeforeAnySave() {
        val src = File("src/main/java/MainActivity.kt").readText()
        assertTrue(src.contains("com.safeiot.privyhub.identity.HubHostField.INPUT_TYPE"))
        assertTrue(src.contains("com.safeiot.privyhub.identity.HubHostField.IME_OPTIONS"))
        val check = src.indexOf("HubHostField.step(")
        val firstSave = src.indexOf("saveCompanionHost(\n                    host", check - 4000)
        val setHub = src.indexOf("PrivyHubIdentity.setHubHost(")
        assertTrue(check > 0 && firstSave > check && setHub > check)
        assertTrue(src.substring(check, firstSave).contains("return@setOnClickListener"))
        assertEquals(1, Regex("PrivyHubIdentity\\.setHubHost\\(").findAll(src).count())
    }
}

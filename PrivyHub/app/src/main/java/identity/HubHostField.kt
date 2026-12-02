package com.safeiot.privyhub.identity

/**
 * B296: the settings' "Hub host" field. On 12-02 the user's first change saved it empty: the save writes exactly what
 * the field holds (its one writer, [PrivyHubIdentity.setHubHost]), so the field was empty when Save was pressed — on a
 * TV, most likely the new name typed into the full-screen keyboard as a suggestion's composing text and dropped when
 * the keyboard was closed with the remote's Back, the field then showing only its grey hint. Two guards:
 *  - the field takes no suggestions and keeps the keyboard out of full screen (what is typed is in the field itself);
 *  - clearing a Hub host that is set takes a second Save, after a plain line on the field.
 */
object HubHostField {
    enum class Step { SAVE, CONFIRM_CLEAR }

    const val CONFIRM_LINE = "Empty: PrivyHub will use the companion host. Press Save again to clear the Hub host."

    /** [stored] the Hub host now; [typed] the field (normalized); [clearAsked] the line was shown at a first Save. */
    fun step(stored: String, typed: String, clearAsked: Boolean): Step =
        if (stored.isNotBlank() && typed.isBlank() && !clearAsked) Step.CONFIRM_CLEAR else Step.SAVE

    /** The field's input type: a URI's text, single line, no suggestions (so nothing is left composing). */
    const val INPUT_TYPE: Int = android.text.InputType.TYPE_CLASS_TEXT or
        android.text.InputType.TYPE_TEXT_VARIATION_URI or
        android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS

    /** The keyboard's Done key, and the field in view while typing (no full-screen editor on a TV). */
    const val IME_OPTIONS: Int = android.view.inputmethod.EditorInfo.IME_ACTION_DONE or
        android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI
}

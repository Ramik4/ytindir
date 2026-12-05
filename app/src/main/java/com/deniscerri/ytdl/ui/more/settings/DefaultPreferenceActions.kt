package com.deniscerri.ytdl.ui.more.settings

import android.content.Context
import android.util.TypedValue
import android.view.LayoutInflater
import android.view.View
import android.view.inputmethod.InputMethodManager
import android.widget.Button
import android.widget.CheckedTextView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import androidx.core.view.isVisible
import androidx.core.widget.NestedScrollView
import androidx.preference.EditTextPreference
import androidx.preference.ListPreference
import androidx.preference.MultiSelectListPreference
import androidx.preference.Preference
import com.deniscerri.ytdl.R
import com.deniscerri.ytdl.databinding.TextinputBinding
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.google.android.material.textfield.TextInputLayout

object DefaultPreferenceActions {
    fun onPreferenceDisplayDialog(context: Context, preference: Preference, callback: () -> Unit) : Boolean {
        val layoutInflater = LayoutInflater.from(context)

        return when (preference) {
            /**
             * Show a [MaterialAlertDialogBuilder] when the preference is a [ListPreference]
             */
            is ListPreference -> {
                // get the index of the previous selected item
                val prefIndex = preference.entryValues.indexOf(preference.value)
                showChoices(context, preference.dialogTitle ?: preference.title, preference.entries, BooleanArray(preference.entries.size) { it == prefIndex }, multiple = false) { checked ->
                    val index = checked.indexOf(true)
                    if (index < 0) return@showChoices
                    // get the new ListPreference value
                    val newValue = preference.entryValues[index].toString()
                    // invoke the on change listeners
                    if (preference.callChangeListener(newValue)) {
                        preference.value = newValue
                    }
                    callback()
                }
                true
            }
            is MultiSelectListPreference -> {
                val selectedItems = preference.entryValues.map {
                    preference.values.contains(it)
                }.toBooleanArray()
                showChoices(context, preference.dialogTitle ?: preference.title, preference.entries, selectedItems, multiple = true) { checked ->
                    val newValues = preference.entryValues
                        .filterIndexed { index, _ -> checked[index] }
                        .map { it.toString() }
                        .toMutableSet()
                    if (preference.callChangeListener(newValues)) {
                        preference.values = newValues
                    }
                    callback()
                }
                true
            }
            is EditTextPreference -> {
                val binding = TextinputBinding.inflate(layoutInflater)
                binding.urlEdittext.setText(preference.text)
                binding.urlTextinput.findViewById<TextInputLayout>(R.id.url_textinput).hint = preference.title
                val dialog = MaterialAlertDialogBuilder(context)
                    .setTitle(preference.title)
                    .setView(binding.root)
                    .setPositiveButton(android.R.string.ok) { _, _ ->
                        val newValue = binding.urlEdittext.text.toString()
                        if (preference.callChangeListener(newValue)) {
                            preference.text = newValue
                        }
                        callback()
                    }
                    .setNegativeButton(R.string.cancel, null)
                dialog.show()
                val imm = context.getSystemService(AppCompatActivity.INPUT_METHOD_SERVICE) as InputMethodManager
                binding.urlEdittext.setSelection(binding.urlEdittext.text!!.length)
                binding.urlEdittext.postDelayed({
                    binding.urlEdittext.requestFocus()
                    imm.showSoftInput(binding.urlEdittext, 0)
                }, 300)

                true
            }
            else -> false
        }
    }

    /**
     * YTindir: a setting's choices in a dialog of our own: compact title and buttons, and the list
     * only scrolls (with a line above and below it) when its choices don't fit on the screen.
     * One choice: picking it closes the dialog; several: OK saves them.
     */
    fun showChoices(
        context: Context,
        title: CharSequence?,
        entries: Array<CharSequence>,
        checked: BooleanArray,
        multiple: Boolean,
        onDone: (BooleanArray) -> Unit
    ) {
        // the dialog's own theme (its surface and text colors) for the views in it
        val builder = MaterialAlertDialogBuilder(context)
        val themed = builder.context
        val inflater = LayoutInflater.from(themed)
        val root = inflater.inflate(R.layout.ytindir_dialog_choices, null)
        val titleView = root.findViewById<TextView>(R.id.choices_title)
        titleView.text = title
        titleView.isVisible = !title.isNullOrBlank()
        val list = root.findViewById<LinearLayout>(R.id.choices_list)
        val scroll = root.findViewById<NestedScrollView>(R.id.choices_scroll)
        val dividerTop = root.findViewById<View>(R.id.choices_divider_top)
        val dividerBottom = root.findViewById<View>(R.id.choices_divider_bottom)

        val dialog = builder.setView(root).create()
        val itemLayout = if (multiple) R.layout.ytindir_dialog_multichoice else R.layout.ytindir_dialog_singlechoice
        val items = entries.mapIndexed { index, entry ->
            (inflater.inflate(itemLayout, list, false) as CheckedTextView).apply {
                text = entry
                isChecked = checked[index]
                background = with(TypedValue()) {
                    themed.theme.resolveAttribute(android.R.attr.selectableItemBackground, this, true)
                    ContextCompat.getDrawable(themed, resourceId)
                }
                list.addView(this)
            }
        }
        items.forEachIndexed { index, item ->
            item.setOnClickListener {
                if (multiple) {
                    checked[index] = !checked[index]
                    item.isChecked = checked[index]
                } else {
                    checked.fill(false)
                    checked[index] = true
                    items.forEachIndexed { i, v -> v.isChecked = i == index }
                    onDone(checked)
                    dialog.dismiss()
                }
            }
        }

        root.findViewById<Button>(R.id.choices_cancel).setOnClickListener { dialog.dismiss() }
        root.findViewById<Button>(R.id.choices_ok).apply {
            isVisible = multiple
            setOnClickListener {
                onDone(checked)
                dialog.dismiss()
            }
        }

        val updateDividers = {
            dividerTop.visibility = if (scroll.canScrollVertically(-1)) View.VISIBLE else View.INVISIBLE
            dividerBottom.visibility = if (scroll.canScrollVertically(1)) View.VISIBLE else View.INVISIBLE
        }
        scroll.setOnScrollChangeListener(NestedScrollView.OnScrollChangeListener { _, _, _, _, _ -> updateDividers() })
        scroll.viewTreeObserver.addOnGlobalLayoutListener { updateDividers() }

        dialog.show()
        // the chosen one in sight when the list is long
        val firstChecked = checked.indexOf(true)
        if (firstChecked > 0) scroll.post { scroll.scrollTo(0, items[firstChecked].top - items[firstChecked].height) }
    }
}

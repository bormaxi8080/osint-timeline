"""Editorial comparisons keyed by stable resource IDs. Keep both languages together."""
COMPARISONS = {
    "singlefile-vs-archivebox": (
        "SingleFile vs ArchiveBox",
        ("Saving a page or building an archive?",
         "Сохранить страницу или собрать архив?"),
        ("60c94505a67998df", "SingleFile",
         "Save the open page as a single HTML file when you need a portable copy to inspect offline.",
         "Сохраните открытую страницу в одном HTML-файле, если нужна переносимая копия для просмотра без сети."),
        ("da03a413997783b7", "ArchiveBox",
         "Choose a self-hosted archive when the starting point is a list of URLs, bookmarks or browsing history.",
         "Если исходный материал — список ссылок, закладки или история браузера, удобнее развернуть собственный архив."),
        ("Check the saved copy against the original and record the source URL and capture time separately.",
         "Сверьте копию с оригиналом и отдельно запишите исходный адрес и время сохранения."),
    ),
    "whisperx-vs-transcriptionsuite": (
        "WhisperX vs Transcription Suite",
        ("Word timing or a local transcription workspace?",
         "Таймкоды отдельных слов или локальная расшифровка?"),
        ("6bee52aa794d3820", "WhisperX",
         "Start here to locate individual words in an interview or distinguish speakers using diarization.",
         "Подходит для поиска отдельных слов на записи интервью и разделения реплик по говорящим."),
        ("5f359780eb8975c5", "Transcription Suite",
         "Start here for a local speech-to-text application with a choice of model backends.",
         "Подходит, если нужно локальное приложение для распознавания речи с выбором модели."),
        ("Test both on the same short recording. Check proper names, overlapping speech and the time of a quoted phrase.",
         "Проверьте оба инструмента на одном фрагменте. Сверьте имена, реплики на фоне другой речи и время начала цитаты."),
    ),
}

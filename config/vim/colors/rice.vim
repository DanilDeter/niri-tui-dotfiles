hi clear
if exists("syntax_on")
  syntax reset
endif
let g:colors_name = "rice"
hi Normal       guifg=#7fdf7f guibg=#0a0f0a
hi NonText      guifg=#2d5f2d guibg=#0a0f0a
hi LineNr       guifg=#5fbf5f guibg=#0d140d
hi CursorLine   guibg=#0d140d
hi CursorLineNr guifg=#a5f0a5 guibg=#0d140d gui=bold
hi Visual       guifg=#a5f0a5 guibg=#1f4d1f
hi Search       guifg=#0a0f0a guibg=#a5f0a5 gui=bold
hi StatusLine   guifg=#a5f0a5 guibg=#1f4d1f gui=bold
hi StatusLineNC guifg=#5fbf5f guibg=#0d140d
hi VertSplit    guifg=#2d5f2d guibg=#0a0f0a
hi Comment      guifg=#5fbf5f gui=italic
hi String       guifg=#a5f0a5
hi Statement    guifg=#a5f0a5 gui=bold
hi Type         guifg=#7fdf7f gui=bold
hi Constant     guifg=#a5f0a5
hi Error        guifg=#ff4d4d guibg=#2a0f0f

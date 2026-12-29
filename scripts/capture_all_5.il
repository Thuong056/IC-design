; Non-blocking hiRegTimer screenshot tour so Qt/X11 repaints EVERY canvas cleanly!
procedure(myOpenForShot(tag cell view vtype isLayout)
  let((w cv bb x1 y1 x2 y2 padX padY)
    foreach(win hiGetWindowList()
      when(win != hiGetCIWindow()
        errset(hiCloseWindow(win))
      )
    )
    w = deOpenCellView("OpAmp_90nm" cell view vtype nil "r")
    when(w
      hiResizeWindow(w list(0:26 1718:950))
      hiRaiseWindow(w)
      when(isLayout
        w->stopLevel = 32
      )
      cv = geGetEditCellView(w)
      when(cv && cv~>bBox
        bb = cv~>bBox
        x1 = xCoord(car(bb))
        y1 = yCoord(car(bb))
        x2 = xCoord(cadr(bb))
        y2 = yCoord(cadr(bb))
        padX = max((x2 - x1) * 0.10 0.25)
        padY = max((y2 - y1) * 0.10 0.25)
        hiZoomIn(w list((x1 - padX):(y1 - padY) (x2 + padX):(y2 + padY)))
      )
      hiRedraw(w)
    )
    printf("OPENED_FOR_SHOT: %s\n" tag)
  )
)

procedure(myMarkReady(tag)
  let((fp)
    fp = outfile("/tmp/shot_ready")
    when(fp
      fprintf(fp "%s\n" tag)
      close(fp)
    )
    printf("MARKED_READY: %s\n" tag)
  )
)

; Schedule sequence via hiRegTimer (tenths of a second) - event loop stays 100% alive!
hiRegTimer("myOpenForShot(\"sch\" \"opamp_2stage\" \"schematic\" \"schematic\" nil)" 20)
hiRegTimer("myMarkReady(\"sch\")" 55)

hiRegTimer("myOpenForShot(\"sym\" \"opamp_2stage\" \"symbol\" \"schematicSymbol\" nil)" 80)
hiRegTimer("myMarkReady(\"sym\")" 110)

hiRegTimer("myOpenForShot(\"tb\" \"opamp_2stage_tb\" \"schematic\" \"schematic\" nil)" 135)
hiRegTimer("myMarkReady(\"tb\")" 165)

hiRegTimer("myOpenForShot(\"tran_tb\" \"opamp_2stage_tran_tb\" \"schematic\" \"schematic\" nil)" 190)
hiRegTimer("myMarkReady(\"tran_tb\")" 220)

hiRegTimer("myOpenForShot(\"lay\" \"opamp_2stage\" \"layout\" \"maskLayout\" t)" 245)
hiRegTimer("myMarkReady(\"lay\")" 285)

; Non-blocking hiRegTimer screenshot tour for OpAmp_90nm LDO views
procedure(ldoOpenForShot(tag cell view vtype isLayout)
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
    printf("LDO_OPENED: %s\n" tag)
  )
)

procedure(ldoMarkReady(tag)
  let((fp)
    fp = outfile("/dev/shm/ldo_work/shot_ready")
    when(fp
      fprintf(fp "%s\n" tag)
      close(fp)
    )
  )
)

hiRegTimer("ldoOpenForShot(\"sch\" \"ldo_90nm\" \"schematic\" \"schematic\" nil)" 20)
hiRegTimer("ldoMarkReady(\"sch\")" 55)

hiRegTimer("ldoOpenForShot(\"sym\" \"ldo_90nm\" \"symbol\" \"schematicSymbol\" nil)" 80)
hiRegTimer("ldoMarkReady(\"sym\")" 110)

hiRegTimer("ldoOpenForShot(\"dc_tb\" \"ldo_90nm_dc_tb\" \"schematic\" \"schematic\" nil)" 135)
hiRegTimer("ldoMarkReady(\"dc_tb\")" 165)

hiRegTimer("ldoOpenForShot(\"stb_tb\" \"ldo_90nm_stb_tb\" \"schematic\" \"schematic\" nil)" 190)
hiRegTimer("ldoMarkReady(\"stb_tb\")" 220)

hiRegTimer("ldoOpenForShot(\"load_tran_tb\" \"ldo_90nm_load_tran_tb\" \"schematic\" \"schematic\" nil)" 245)
hiRegTimer("ldoMarkReady(\"load_tran_tb\")" 275)

hiRegTimer("ldoOpenForShot(\"line_tran_tb\" \"ldo_90nm_line_tran_tb\" \"schematic\" \"schematic\" nil)" 300)
hiRegTimer("ldoMarkReady(\"line_tran_tb\")" 330)

hiRegTimer("ldoOpenForShot(\"psrr_tb\" \"ldo_90nm_psrr_tb\" \"schematic\" \"schematic\" nil)" 355)
hiRegTimer("ldoMarkReady(\"psrr_tb\")" 385)

hiRegTimer("ldoOpenForShot(\"lay\" \"ldo_90nm\" \"layout\" \"maskLayout\" t)" 410)
hiRegTimer("ldoMarkReady(\"lay\")" 455)

hiRegTimer("exit()" 500)

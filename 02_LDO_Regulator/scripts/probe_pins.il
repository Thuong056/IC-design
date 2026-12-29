let((cells)
  cells = list(
    list("gpdk090" "resnsppoly" "symbol")
    list("gpdk090" "pmos1v" "symbol")
    list("analogLib" "iprobe" "symbol")
    list("analogLib" "ipulse" "symbol")
    list("analogLib" "res" "symbol")
    list("OpAmp_90nm" "opamp_2stage" "symbol")
  )
  foreach(c cells
    let((cv)
      cv = dbOpenCellViewByType(car(c) cadr(c) caddr(c) nil "r")
      printf("CELL_INFO %s/%s/%s\n" car(c) cadr(c) caddr(c))
      if(cv then
        foreach(tm cv~>terminals
          foreach(pn tm~>pins
            foreach(fg pn~>figs
              printf("  PIN_INFO %s (%s): bBox=%L\n" tm~>name tm~>direction fg~>bBox)
            )
          )
        )
        dbClose(cv)
      else
        printf("  PIN_INFO NOT_FOUND\n")
      )
    )
  )
)
exit()

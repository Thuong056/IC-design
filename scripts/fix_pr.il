let((layCv oldPr newPr)
  layCv = dbOpenCellViewByType("OpAmp_90nm" "opamp_2stage" "layout" "maskLayout" "a")
  if(layCv then
    oldPr = layCv~>prBoundary
    printf("BEFORE bBox=%L pr=%L\n" layCv~>bBox oldPr~>points)
    when(oldPr
      dbDeleteObject(oldPr)
    )
    newPr = dbCreatePRBoundary(layCv list(-2.5:-53.5 -2.5:9.0 89.5:9.0 89.5:-53.5))
    dbSave(layCv)
    printf("AFTER bBox=%L pr=%L\n" layCv~>bBox newPr~>points)
    dbClose(layCv)
  else
    printf("FAILED_OPEN_LAYOUT\n")
  )
)
exit()

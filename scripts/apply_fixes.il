; Set ALL MOSFET properties explicitly (l, fw, fingers, w, ad, as, pd, ps, editAreaPerim)
; using a clean table so NOTHING resets to 120n/100n!
let((cv specs)
  specs = list(
    list("M8" "2u" "400n" "2"  "4u"  "560f" "4.56u")
    list("M5" "2u" "400n" "4"  "8u"  "560f" "4.56u")
    list("M1" "2u" "400n" "6"  "12u" "560f" "4.56u")
    list("M2" "2u" "400n" "6"  "12u" "560f" "4.56u")
    list("M7" "2u" "400n" "10" "20u" "560f" "4.56u")
    list("M3" "1u" "400n" "2"  "2u"  "280f" "2.56u")
    list("M4" "1u" "400n" "2"  "2u"  "280f" "2.56u")
    list("M6" "1u" "400n" "10" "10u" "280f" "2.56u")
  )
  cv = dbOpenCellViewByType("OpAmp_90nm" "opamp_2stage" "schematic" "schematic" "a")
  when(cv
    foreach(sp specs
      let((iname fw l fin w ad pd inst cdf)
        iname = nth(0 sp)
        fw    = nth(1 sp)
        l     = nth(2 sp)
        fin   = nth(3 sp)
        w     = nth(4 sp)
        ad    = nth(5 sp)
        pd    = nth(6 sp)
        inst = dbFindAnyInstByName(cv iname)
        when(inst
          dbReplaceProp(inst "l" "string" l)
          dbReplaceProp(inst "fw" "string" fw)
          dbReplaceProp(inst "fingers" "string" fin)
          dbReplaceProp(inst "w" "string" w)
          dbReplaceProp(inst "m" "string" "1")
          dbReplaceProp(inst "ad" "string" ad)
          dbReplaceProp(inst "as" "string" ad)
          dbReplaceProp(inst "pd" "string" pd)
          dbReplaceProp(inst "ps" "string" pd)
          dbReplaceProp(inst "editAreaPerim" "boolean" t)
          cdf = cdfGetInstCDF(inst)
          printf("CHECK_MOS %s: l=%L fw=%L fin=%L w=%L ad=%L as=%L pd=%L ps=%L\n"
            iname
            cdfFindParamByName(cdf "l")~>value
            cdfFindParamByName(cdf "fw")~>value
            cdfFindParamByName(cdf "fingers")~>value
            cdfFindParamByName(cdf "w")~>value
            cdfFindParamByName(cdf "ad")~>value
            cdfFindParamByName(cdf "as")~>value
            cdfFindParamByName(cdf "pd")~>value
            cdfFindParamByName(cdf "ps")~>value)
        )
      )
    )
    schCheck(cv)
    dbSave(cv)
    dbClose(cv)
  )
)

; Verify & fix PRBOUNDARY in layout (check exact points)
let((layCv oldPr newPr)
  layCv = dbOpenCellViewByType("OpAmp_90nm" "opamp_2stage" "layout" "maskLayout" "a")
  when(layCv
    oldPr = layCv~>prBoundary
    when(oldPr
      printf("OLD_PR=%L\n" oldPr~>points)
      dbDeleteObject(oldPr)
    )
    newPr = dbCreatePRBoundary(layCv list(list(-2.5 -53.5) list(-2.5 9.0) list(89.5 9.0) list(89.5 -53.5)))
    printf("NEW_PR=%L BBOX=%L\n" newPr~>points layCv~>bBox)
    dbSave(layCv)
    dbClose(layCv)
  )
)
printf("RESTORE_EXACT_DONE\n")
exit()

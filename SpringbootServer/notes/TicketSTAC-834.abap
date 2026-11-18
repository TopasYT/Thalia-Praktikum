METHOD add_customer_fields.

  DATA: vmstd_mvke    TYPE mvke-vmstd,
        vmsta_mvke    TYPE mvke-vmsta.
  
  " ....


* Preisbindungskennzeichen und weitere Verkaufsmerkmale
  SELECT SINGLE pbind,
                zzshop_id,
                vmstd,
                vmsta
    FROM mvke
   WHERE matnr = @pi_mara-matnr AND
         vkorg = @pi_wlk2-vkorg AND
         vtweg = @pi_wlk2-vtweg
    INTO (@pbind_mvke, @shop_id_mvke, @vmstd_mvke, @vmsta_mvke).

  " ....

  WHEN 'VMSTD'.
    
    IF vmsta_mvke <> 'Z1'.
      CLEAR vmstd_mvke.
    ENDIF.

    e2wxx01-fldgrp  = 'MVKE'.
    e2wxx01-fldval  = vmstd_mvke.

  WHEN OTHERS.
    CONTINUE.
    
  " ....

ENDMETHOD.

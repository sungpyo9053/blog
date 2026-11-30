<?php
// biggest <table> per published EN post (or KO with: wp eval-file glance_export.php ko) + the heading right before it
$ko=isset($args[0])&&$args[0]==="ko"; $st=$args[1]??"publish"; // 2nd arg: future for scheduled EN (scheduled KO stay untouched)
$out=[];
foreach(get_posts(["post_type"=>$ko?"post":"hunt_en","post_status"=>$st,"numberposts"=>-1,"post__not_in"=>[2419,2421,2521,2523]]) as $p){ // pipeline/publisher posts stay untouched
  $c=$p->post_content; if(strpos($c,'hl-glance')!==false || strpos($c,'/card-')!==false) continue; // summary cards already cover the table
  if(!preg_match_all('#<table.*?</table>#s',$c,$m,PREG_OFFSET_CAPTURE)) continue;
  $best=null; foreach($m[0] as $t){ $n=substr_count($t[0],'<td'); if(!$best||$n>$best[2]) $best=[$t[0],$t[1],$n]; }
  $pre=substr($c,0,$best[1]); preg_match_all('#<h[23][^>]*>(.*?)</h[23]>#s',$pre,$h);
  $out[]=["id"=>$p->ID,"title"=>$p->post_title,"heading"=>$h[1]?wp_strip_all_tags(end($h[1])):$p->post_title,"table"=>$best[0],"lang"=>$ko?"ko":"en"];
}
echo json_encode($out);

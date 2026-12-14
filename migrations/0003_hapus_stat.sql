-- Prioritas disederhanakan menjadi Biasa dan Cito. Order STAT lama menjadi Cito (nomor antrean lama tetap).
UPDATE lab_order SET prioritas='cito' WHERE prioritas='stat';

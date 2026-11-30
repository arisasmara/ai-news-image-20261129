"""News-image renderer for make.fun news-image-20261129 (round 1).

Draws the v8 one-day world-news poster: 3 heroes + 8 panels + 24 supporting
stories, a real-coastline world map, a big-numbers strip, a UTC timeline, a
DATE CHECK box and a sources line. Rendered fresh for the 29 November 2026
edition from the locked story set. Page 1024x1024, DejaVu Sans.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 16
CONTENT_W = W - 2 * MARGIN  # 992

# --- colours ---------------------------------------------------------------
WHITE = (255, 255, 255)
INK = (28, 28, 28)
NAVY = (20, 40, 90)
RED = (179, 39, 30)
GREY_LINE = (205, 205, 205)
GREY_TEXT = (90, 90, 90)
CHIP_FILL = (52, 52, 52)
CHIP_GREEN = (0, 128, 0)
CHIP_COLORS = {
    "CONFIRMED": (0, 128, 0),
    "OFFICIAL": (0, 102, 204),
    "REPORTED": (139, 69, 19),
    "CLAIM": (200, 30, 30),
    "PROPOSAL": (230, 120, 0),
}
OCEAN = (200, 220, 235)
LAND_TAN = (210, 190, 150)
LEGEND_FILL = (239, 237, 231)
LEGEND_OUTLINE = (220, 216, 206)
STRIP_BG = (246, 244, 238)

REGION_COLORS = {
    "EUROPE": (31, 78, 156),
    "ASIA": (179, 39, 30),
    "MIDDLE EAST": (168, 106, 0),
    "AMERICAS": (23, 114, 69),
    "AFRICA": (107, 45, 143),
    "OCEANIA": (14, 110, 110),
}
REGION_ORDER = ["EUROPE", "ASIA", "MIDDLE EAST", "AMERICAS", "AFRICA", "OCEANIA"]

CERT_LEGEND = [
    ("CONFIRMED", "certain"),
    ("OFFICIAL", "official statement"),
    ("REPORTED", "named outlets"),
    ("CLAIM", "one side's claim"),
    ("PROPOSAL", "announced plan"),
]

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fb(size):
    return ImageFont.truetype(FONT_BOLD, size)


def fr(size):
    return ImageFont.truetype(FONT_REG, size)


# --- world coastline (Natural Earth 110m land, processed fresh this session)
# Exterior rings only, Antarctica excluded, Douglas-Peucker tol 0.8 deg,
# rounded to 0.1 deg. LAND_HOLES holds the Caspian Sea ring (drawn as ocean).
LAND_POLYS = [
    [(-67.8,-53.9),(-65.0,-54.7),(-69.2,-55.5),(-74.7,-52.8),(-71.1,-54.1),(-69.3,-52.5)],
    [(-58.5,-51.1),(-58.0,-51.9),(-61.2,-51.9)],
    [(70.3,-49.7),(68.7,-49.8),(68.9,-48.6)],
    [(145.4,-40.8),(148.3,-40.9),(147.9,-43.2),(146.0,-43.5)],
    [(173.0,-40.9),(174.2,-41.3),(173.1,-43.9),(169.3,-46.6),(166.7,-46.2)],
    [(174.6,-36.2),(176.8,-37.9),(178.5,-37.7),(175.2,-41.7),(173.8,-39.5),(174.7,-37.4),(172.6,-34.5)],
    [(50.1,-13.6),(50.4,-15.7),(47.1,-24.9),(44.0,-25.0),(43.3,-22.1),(44.4,-16.2),(47.7,-14.6),(49.2,-12.0)],
    [(143.6,-13.8),(145.4,-15.0),(146.4,-19.0),(153.1,-26.1),(152.9,-31.6),(150.0,-37.4),(146.3,-39.0),(145.0,-37.9),(143.6,-38.8),(140.6,-38.0),(138.2,-34.4),(136.8,-35.3),(137.8,-32.9),(136.0,-34.9),(134.3,-32.6),(131.3,-31.5),(118.0,-35.1),(115.0,-34.2),(115.7,-31.6),(113.3,-26.1),(114.2,-26.3),(113.4,-24.4),(114.1,-21.8),(120.9,-19.7),(125.7,-14.2),(129.6,-15.0),(132.4,-11.1),(136.5,-11.9),(135.5,-15.0),(140.2,-17.7),(142.5,-10.7)],
    [(124.4,-10.1),(123.5,-10.2),(127.3,-8.4)],
    [(117.9,-8.1),(119.1,-8.7),(116.7,-9.0)],
    [(108.6,-6.8),(115.7,-8.4),(105.4,-6.9),(106.1,-5.9)],
    [(134.7,-6.2),(134.2,-6.9),(134.5,-5.4)],
    [(152.0,-5.5),(148.3,-5.7),(150.8,-5.5),(151.5,-4.2)],
    [(130.5,-3.1),(130.8,-3.9),(127.9,-3.4)],
    [(134.1,-1.2),(135.5,-3.4),(138.3,-1.7),(144.6,-3.9),(150.7,-10.6),(147.9,-10.1),(144.7,-7.6),(142.6,-9.3),(137.6,-8.4),(138.7,-7.3),(137.9,-5.4),(133.0,-4.1),(132.0,-2.8),(133.7,-2.2),(130.5,-0.9)],
    [(125.2,1.4),(120.2,0.2),(120.9,-1.4),(123.3,-0.6),(121.5,-1.9),(123.2,-5.3),(121.5,-4.6),(121.0,-2.6),(120.4,-5.5),(119.4,-5.4),(118.8,-2.8),(120.0,0.6)],
    [(128.7,1.1),(128.1,-0.9),(127.9,2.2)],
    [(105.8,-5.9),(102.6,-4.2),(95.3,5.5),(97.5,5.2),(103.8,0.1),(103.4,-0.7),(106.1,-3.1)],
    [(117.9,1.8),(119.0,0.9),(117.8,0.8),(116.1,-4.0),(110.2,-2.9),(109.1,-0.5),(109.7,2.0),(113.0,3.1),(116.7,6.9),(119.2,5.4),(117.3,3.2)],
    [(126.4,8.4),(125.4,5.6),(123.6,7.8),(121.9,7.2),(125.4,9.8)],
    [(81.2,6.2),(79.9,6.8),(80.1,9.8),(81.8,7.5)],
    [(124.0,10.3),(123.0,9.0),(122.4,9.7),(124.1,11.2)],
    [(118.5,9.3),(117.2,8.4),(119.5,11.4)],
    [(121.9,11.9),(123.1,11.6),(122.0,10.4)],
    [(125.5,12.2),(124.8,10.1),(124.3,12.6)],
    [(121.5,13.1),(121.3,12.2),(120.3,13.5)],
    [(121.3,18.5),(122.5,17.1),(121.7,14.3),(124.0,13.8),(124.1,12.5),(120.1,15.0)],
    [(-72.6,19.9),(-68.3,18.6),(-71.4,17.6),(-74.5,18.3),(-72.3,18.7),(-73.4,19.6)],
    [(110.3,18.7),(108.6,19.4),(110.8,20.1)],
    [(-155.5,19.1),(-155.9,20.3),(-154.8,19.5)],
    [(-79.7,22.8),(-74.2,20.3),(-77.8,19.9),(-77.1,20.4),(-78.7,21.6),(-81.8,22.6),(-85.0,21.9),(-82.3,23.2)],
    [(121.2,22.8),(120.7,22.0),(120.1,23.6),(121.5,25.3)],
    [(15.5,38.2),(15.1,36.6),(12.4,37.6)],
    [(9.2,41.2),(9.7,39.2),(8.8,38.9),(8.2,41.0)],
    [(141.0,37.1),(140.3,35.1),(135.8,33.5),(135.1,34.6),(131.0,33.9),(132.0,33.1),(130.2,31.4),(129.4,33.3),(132.6,35.4),(135.7,35.5),(136.7,37.3),(139.4,38.2),(139.9,40.6),(141.4,41.4)],
    [(9.6,42.2),(9.2,41.4),(8.5,42.3),(9.4,43.0)],
    [(143.9,44.2),(145.3,44.4),(145.5,43.3),(140.0,41.6),(142.0,45.6)],
    [(-56.1,50.7),(-56.8,49.8),(-53.5,49.2),(-53.1,46.7),(-54.2,47.8),(-55.4,46.9),(-59.3,47.6),(-55.4,51.6)],
    [(143.6,50.7),(144.7,49.0),(143.2,49.3),(143.5,46.1),(142.1,46.0),(142.2,54.2)],
    [(-6.8,52.3),(-10.0,51.8),(-9.7,53.9),(-6.7,55.2),(-5.7,54.6)],
    [(12.7,55.6),(12.1,54.8),(10.9,55.8)],
    [(-153.0,57.1),(-154.7,57.5),(-152.1,57.6)],
    [(-3.0,58.6),(-4.1,57.6),(-2.0,57.7),(-3.1,56.0),(1.7,52.7),(1.4,51.3),(-5.2,50.0),(-3.4,51.4),(-5.3,52.0),(-4.2,52.3),(-4.6,53.5),(-2.9,54.0),(-6.1,56.8),(-5.0,58.6)],
    [(-85.2,65.7),(-80.1,63.7),(-87.2,63.5)],
    [(-14.5,66.5),(-13.6,65.1),(-18.7,63.5),(-22.8,64.0),(-21.8,64.4),(-24.0,64.9),(-22.2,65.4),(-24.3,65.6)],
    [(-75.9,67.1),(-77.2,67.6),(-75.1,68.0)],
    [(-175.0,66.6),(-169.9,66.0),(-172.5,65.4),(-173.0,64.3),(-178.7,66.1),(-180,65.0),(-180,69.0)],
    [(-95.6,69.1),(-99.8,69.4),(-98.2,70.1)],
    [(-178.7,70.9),(-180,71.5),(-177.6,71.3)],
    [(-90.5,69.5),(-90.6,68.5),(-89.2,69.3),(-87.4,67.2),(-85.5,69.9),(-82.6,69.7),(-81.3,69.2),(-81.3,67.6),(-85.8,66.6),(-93.2,62.0),(-94.7,58.9),(-92.3,57.1),(-82.3,55.1),(-82.1,53.3),(-79.9,51.2),(-78.6,52.6),(-79.8,54.7),(-76.5,56.5),(-78.5,58.8),(-77.3,59.9),(-78.1,62.3),(-73.8,62.4),(-69.6,61.1),(-69.3,59.0),(-67.6,58.2),(-64.6,60.3),(-61.8,56.3),(-57.3,54.6),(-55.7,52.1),(-60.0,50.2),(-66.4,50.2),(-71.1,46.8),(-65.1,49.2),(-64.5,46.2),(-61.5,45.9),(-60.5,47.0),(-59.8,45.9),(-65.4,43.5),(-66.2,44.5),(-64.4,45.3),(-67.1,45.1),(-70.7,43.0),(-70.0,41.6),(-75.5,39.5),(-75.9,37.2),(-76.3,39.2),(-75.7,35.6),(-81.3,31.4),(-80.4,25.2),(-84.1,30.1),(-93.8,29.7),(-96.6,28.3),(-97.9,22.4),(-96.3,19.3),(-94.4,18.1),(-92.0,18.7),(-90.3,21.0),(-87.1,21.5),(-88.9,15.9),(-83.4,15.3),(-83.8,11.1),(-81.4,8.8),(-79.6,9.6),(-76.8,8.6),(-74.9,11.1),(-71.8,12.4),(-71.7,9.1),(-69.9,12.2),(-68.2,10.6),(-61.9,10.7),(-62.4,9.9),(-57.1,6.0),(-51.3,4.2),(-50.4,-0.1),(-44.9,-1.6),(-44.6,-2.7),(-40.0,-2.9),(-35.6,-5.1),(-34.7,-7.3),(-38.7,-13.1),(-40.9,-21.9),(-47.6,-24.9),(-48.9,-28.7),(-53.8,-34.4),(-58.4,-33.9),(-56.8,-36.9),(-59.2,-38.7),(-62.3,-38.8),(-62.7,-41.0),(-65.1,-41.1),(-63.5,-42.6),(-67.3,-45.6),(-66.0,-48.1),(-69.1,-50.7),(-68.2,-52.3),(-71.0,-53.8),(-74.9,-52.3),(-75.6,-48.7),(-74.1,-46.9),(-75.6,-46.6),(-72.7,-42.4),(-74.3,-43.2),(-73.6,-37.2),(-71.4,-32.4),(-70.2,-19.8),(-71.5,-17.4),(-76.0,-14.6),(-81.2,-6.1),(-79.8,-2.7),(-80.9,-1.1),(-77.1,3.8),(-78.2,8.3),(-79.6,8.9),(-80.9,7.2),(-85.7,9.9),(-87.5,13.3),(-103.5,18.3),(-105.5,19.9),(-106.0,22.8),(-114.8,31.8),(-109.4,23.2),(-112.2,24.7),(-115.1,27.7),(-114.2,28.6),(-117.3,33.0),(-120.6,34.6),(-124.4,40.3),(-124.7,48.2),(-122.6,47.1),(-122.8,49.0),(-127.4,50.8),(-134.1,58.1),(-147.1,60.9),(-151.7,59.2),(-150.6,61.3),(-158.4,56.0),(-164.8,54.4),(-157.7,57.6),(-157.0,58.9),(-162.0,58.7),(-161.9,59.6),(-166.1,61.5),(-164.6,63.1),(-160.8,63.8),(-160.8,64.8),(-165.0,64.4),(-168.1,65.7),(-161.7,66.1),(-166.8,68.4),(-156.6,71.4),(-136.5,68.9),(-128.1,70.5),(-108.9,67.4),(-108.2,68.7),(-106.2,68.8),(-101.5,67.6),(-97.7,68.6),(-96.1,67.3),(-94.2,69.1),(-96.5,70.1),(-95.2,71.9)],
    [(-114.2,73.1),(-109.9,73.0),(-108.2,71.7),(-108.4,73.1),(-106.5,73.1),(-101.1,69.6),(-113.3,68.5),(-117.3,70.0),(-112.4,70.4),(-119.4,71.6)],
    [(-86.6,73.2),(-82.3,73.8),(-80.7,72.1),(-77.8,72.7),(-72.2,71.6),(-67.0,69.2),(-68.8,68.7),(-61.9,66.9),(-63.9,65.0),(-68.0,66.3),(-64.7,63.4),(-68.8,63.7),(-66.2,61.9),(-74.8,64.7),(-77.7,64.2),(-77.9,65.3),(-74.0,65.5),(-72.9,67.7),(-79.0,70.2),(-89.9,71.2),(-89.4,73.1),(-85.8,73.8)],
    [(-100.4,73.8),(-97.4,73.8),(-98.1,73.0),(-96.7,71.7),(-102.5,72.5),(-100.4,72.7),(-101.5,73.4)],
    [(-93.2,72.8),(-95.4,72.1),(-96.0,73.4),(-90.5,73.9)],
    [(-120.5,71.4),(-125.9,71.9),(-123.9,73.7),(-124.9,74.3),(-115.5,73.5)],
    [(145.1,75.6),(137.0,75.3),(138.8,76.1)],
    [(-98.5,76.7),(-98.2,75),(-102.5,75.6)],
    [(-108.2,76.2),(-105.7,75.5),(-112.2,74.4),(-113.9,74.7),(-111.8,75.2),(-117.7,75.2),(-115.4,76.5)],
    [(57.5,70.7),(51.5,72.0),(55.6,75.1),(68.9,76.5),(58.5,74.3),(55.4,72.4)],
    [(-94.7,77.1),(-79.8,74.9),(-89.8,74.5),(-97.1,76.8)],
    [(-116.2,77.6),(-117.1,76.5),(-122.9,76.1)],
    [(107.0,77.0),(114.1,75.8),(109.4,74.2),(127.0,73.6),(131.3,70.8),(132.3,71.8),(139.9,71.5),(139.1,72.4),(140.5,72.8),(169.6,68.7),(170.8,69.0),(170.5,70.1),(175.7,69.9),(180,69.0),(180,65.0),(177.4,64.6),(179.2,62.3),(173.7,61.7),(170.3,59.9),(163.5,59.9),(162.0,58.2),(163.2,57.6),(162.1,54.9),(156.8,51.0),(155.9,56.8),(164.5,62.6),(160.1,60.5),(159.3,61.8),(156.7,61.4),(154.2,59.8),(155.0,59.1),(142.2,59.0),(135.1,54.7),(139.9,54.2),(141.4,52.2),(138.2,46.3),(127.5,39.8),(129.5,36.8),(129.1,35.1),(126.5,34.4),(126.9,36.9),(124.7,38.1),(125.3,39.6),(121.1,38.9),(121.6,40.9),(118.0,39.2),(118.9,37.4),(122.4,37.5),(119.2,34.9),(121.9,31.7),(121.7,28.2),(115.9,22.8),(110.8,21.4),(110.4,20.3),(108.5,21.7),(105.9,19.8),(109.3,13.4),(109.2,11.7),(105.2,8.6),(105.1,9.9),(100.1,13.4),(99.2,9.2),(103.0,5.5),(104.2,1.3),(101.4,2.8),(100.1,6.5),(98.3,7.8),(98.8,11.4),(97.2,16.9),(94.2,16.0),(94.3,18.2),(91.4,22.8),(87.0,21.5),(80.3,15.9),(79.9,10.4),(77.5,8.0),(73.5,16.0),(72.6,21.4),(70.5,20.9),(66.4,25.4),(57.4,25.7),(56.5,27.1),(54.7,26.5),(51.5,27.9),(50.1,30.1),(48.0,30.0),(51.8,24.0),(54.0,24.1),(56.4,26.4),(56.8,24.2),(59.8,22.3),(55.3,17.2),(43.5,12.6),(42.6,16.8),(34.6,28.1),(34.9,29.5),(33.9,27.6),(32.4,29.9),(36.9,22.0),(37.5,18.6),(43.3,12.4),(42.7,11.7),(44.6,10.4),(51.1,12.0),(51.0,10.6),(47.7,4.2),(39.2,-4.7),(40.8,-14.7),(34.8,-19.8),(35.6,-23.7),(32.6,-25.7),(32.2,-28.8),(25.8,-33.9),(18.4,-34.1),(11.8,-18.1),(13.7,-10.7),(11.9,-5.0),(8.8,-1.1),(9.4,3.7),(8.5,4.8),(5.9,4.3),(4.3,6.3),(-2.0,4.7),(-9.0,4.8),(-16.6,12.2),(-17.6,14.7),(-16.1,18.1),(-17.0,21.9),(-5.9,35.8),(-2.2,35.2),(9.5,37.4),(11.1,36.9),(10.3,33.8),(19.1,30.3),(21.5,32.8),(28.9,30.9),(33.8,31.0),(36.2,36.7),(27.6,36.7),(26.2,39.5),(33.5,42.0),(38.3,40.9),(41.7,42.0),(36.7,45.2),(39.1,47.3),(35.0,46.3),(36.3,45.1),(33.9,44.4),(32.5,45.3),(33.3,46.1),(30.7,46.6),(27.7,42.6),(28.8,41.1),(22.6,40.3),(24.0,37.7),(22.5,36.4),(19.4,40.3),(19.5,41.7),(13.1,45.7),(12.6,44.1),(18.5,40.2),(16.9,40.4),(16.1,38.0),(15.4,40.0),(8.9,44.4),(3.1,43.1),(-2.1,36.7),(-5.4,35.9),(-8.9,36.9),(-9.4,43.0),(-1.4,44.0),(-1.2,46.0),(-4.6,48.7),(-1.6,48.6),(-1.9,49.8),(1.3,50.1),(4.7,53.1),(8.1,53.5),(8.5,57.1),(10.6,57.7),(9.7,55.5),(10.9,54.0),(19.7,54.4),(21.3,55.2),(21.6,57.4),(24.1,57.0),(23.3,59.2),(29.1,60.0),(21.3,60.7),(21.5,63.2),(25.4,65.1),(22.2,65.7),(17.8,62.7),(17.1,61.3),(18.8,60.1),(15.9,56.1),(12.9,55.4),(10.4,59.5),(5.7,58.6),(5.0,62.0),(14.8,67.8),(24.5,71.0),(28.2,71.2),(41.1,67.5),(38.4,66.0),(33.2,66.6),(37.0,63.8),(37.2,65.1),(39.6,64.5),(42.1,66.5),(43.9,66.1),(43.5,68.6),(46.3,68.3),(46.3,66.7),(53.7,68.9),(59.9,68.3),(61.1,68.9),(60.6,69.9),(68.5,68.1),(69.2,68.6),(66.9,69.5),(66.7,71.0),(69.2,72.8),(72.6,72.8),(71.8,71.4),(73.7,68.4),(71.3,66.3),(72.4,66.2),(75.1,67.8),(73.1,71.4),(74.7,72.8),(76.4,71.2),(75.9,71.9),(77.6,72.3),(81.5,71.8),(80.5,73.6),(86.8,73.9),(86.0,74.5),(87.2,75.1),(104.4,77.7)],
    [(-100.1,78.3),(-105.2,78.4),(-104.2,78.7),(-105.5,79.3)],
    [(105.1,78.3),(99.4,77.9),(102.1,79.3)],
    [(18.3,79.7),(21.5,79.0),(15.9,76.8),(10.4,79.7)],
    [(25.4,80.4),(27.4,80.1),(17.4,80.3)],
    [(99.9,78.9),(91.2,80.3),(95.9,81.3),(100.2,79.8)],
    [(-87.0,79.7),(-85.8,79.3),(-90.8,78.2),(-96.7,80.2),(-92.4,81.3)],
    [(-68.5,83.1),(-61.9,82.6),(-76.9,79.3),(-75.4,78.5),(-80.6,76.2),(-89.5,76.5),(-87.8,77.2),(-88.3,77.9),(-85.0,77.5),(-88.0,78.4),(-85.1,79.3),(-86.9,80.3),(-81.8,80.5),(-91.6,81.9)],
    [(-27.1,83.5),(-20.8,82.7),(-31.9,82.2),(-12.2,81.3),(-20.0,80.2),(-17.7,80.1),(-19.7,78.8),(-18.5,77.0),(-21.7,76.6),(-19.8,76.1),(-20.7,75.2),(-19.4,74.3),(-23.6,73.3),(-22.3,72.2),(-24.8,72.3),(-21.8,70.7),(-25.5,71.4),(-26.4,70.2),(-22.3,70.1),(-39.8,65.5),(-42.8,62.7),(-43.4,60.1),(-48.3,60.9),(-51.6,63.6),(-54.0,67.2),(-50.9,69.9),(-54.7,69.6),(-54.4,70.8),(-51.4,70.6),(-55.8,71.7),(-54.7,72.6),(-58.6,75.5),(-68.5,76.1),(-71.4,77.0),(-66.8,77.4),(-73.3,78.0),(-65.7,79.4),(-68.0,80.1),(-62.7,81.8),(-44.5,81.7),(-46.8,82.6)],
]
LAND_HOLES = [
    [(49.1,41.3),(50.4,40.3),(48.9,38.8),(49.2,37.6),(53.8,37.0),(52.7,40.0),(54.7,41.0),(53.7,42.1),(52.8,41.1),(50.3,44.6),(53.0,45.3),(53.0,46.9),(49.1,46.4),(46.7,44.6)],
]


# --- locked story set: Sunday 29 November 2026 --------------------------------
DATE_STR = "SUNDAY 29 NOVEMBER 2026"
COUNTS_STR = "35 STORIES \u2022 6 REGIONS \u2022 17 FIELDS"

# (number, title, sub, region, certainty, scene, why-it-matters)
HEROES = [
    (1, "SPAIN TURNS RIGHT",
     "PP + Vox win 184 seats \u2014 S\u00e1nchez out",
     "EUROPE", "CONFIRMED", "spain",
     "The right wins outright in a big eurozone economy \u2014 Vox enters "
     "government for the first time since Franco."),
    (2, "ZELENSKY OFFERS CEASEFIRE",
     "Freeze the front line \u2014 Trump: \u201cprogress\u201d",
     "EUROPE", "CONFIRMED", "ceasefire",
     "Kyiv openly offers freezing the front line as a big compromise \u2014 "
     "and Trump welcomes it."),
    (3, "PAKISTAN'S ASTRONAUT HOME",
     "Shenzhou-23 lands after 5 days in orbit",
     "ASIA", "CONFIRMED", "shenzhou",
     "Pakistan's first space visit ends with a flawless night landing "
     "after five historic days."),
]

# (number, title, sub, region, certainty, scene)
PANELS = [
    (4, "OPEC+ DEADLOCK", "No 2027 quotas \u2014 decision deferred to June",
     "MIDDLE EAST", "CONFIRMED", "opec"),
    (5, "MINES IN HORMUZ", "Tankers hit, US says \u2014 drone sunk",
     "MIDDLE EAST", "CLAIM", "hormuz"),
    (6, "SWISS EASE ARMS RULES", "54.3% back exports to 36 allies",
     "EUROPE", "CONFIRMED", "swiss"),
    (7, "FRANCE WIN FIRST TITLE", "40\u201334 over South Africa at Twickenham",
     "EUROPE", "CONFIRMED", "rugby"),
    (8, "PAKISTAN TROOPS TO SAUDI", "Houthis claim Jeddah port strike",
     "MIDDLE EAST", "CONFIRMED", "troops"),
    (9, "ANTONELLI WINS IN QATAR", "Youngest champion's 10th win",
     "MIDDLE EAST", "CONFIRMED", "f1"),
    (10, "140 DRONES OVERNIGHT", "Odesa, Zaporizhzhia hit \u2014 civilians killed",
     "EUROPE", "CONFIRMED", "drones"),
    (11, "ISRAEL LETS ISF IN", "Pilot force to enter Gaza",
     "MIDDLE EAST", "CONFIRMED", "isf"),
]

# (number, title, sub, region, certainty)
SUPPORTING = [
    (12, "BANGLADESH CLASHES KILL 2", "Ahead of Hasina's planned return",
     "ASIA", "CONFIRMED"),
    (13, "11 MINERS KILLED", "Gunmen ambush trucks in Balochistan",
     "ASIA", "CONFIRMED"),
    (14, "MYANMAR STRIKES KILL 70+", "Two days of air raids \u2014 opposition says",
     "ASIA", "REPORTED"),
    (15, "ECUADOR VOTES AMID FLOODS", "Turnout tops 80% \u2014 13.8M voters",
     "AMERICAS", "CONFIRMED"),
    (16, "CHINA: REUNIFICATION UNSTOPPABLE", "Beijing answers Taiwan vote",
     "ASIA", "CONFIRMED"),
    (17, "KREMLIN BLAMES EUROPE", "Europe \u201chindering\u201d peace efforts",
     "EUROPE", "CONFIRMED"),
    (18, "IRAN PRESSES IRAQ", "Secure borders, Tehran urges",
     "MIDDLE EAST", "CONFIRMED"),
    (19, "HOUTHIS NAME PEACE TERMS", "Ceasefire, open ports, oil exports",
     "MIDDLE EAST", "CONFIRMED"),
    (20, "NZ LEAD BY 243", "Day 3 in Christchurch \u2014 Jurel 88",
     "OCEANIA", "CONFIRMED"),
    (21, "KHARKIV FACTORY HIT", "Russia claims ammo plant strike",
     "EUROPE", "CONFIRMED"),
    (22, "ARSENAL 2\u20132 CITY", "Gunners stay six points clear",
     "EUROPE", "CONFIRMED"),
    (23, "SPACEX DENIES STARLINK CLAIM", "\u201cPatently false\u201d \u2014 Musk's firm",
     "AMERICAS", "CONFIRMED"),
    (24, "SUDAN DRONES KILL 14", "Civilians hit in West Kordofan",
     "AFRICA", "REPORTED"),
    (25, "EISENKOT REBUFFS NETANYAHU", "Unity talks collapse \u2014 no deal",
     "MIDDLE EAST", "CONFIRMED"),
    (26, "SEOUL: KIM MAY VISIT CHINA", "Intel points to trip \u2014 Lee",
     "ASIA", "REPORTED"),
    (27, "NK HACKERS STOLE $13BN", "Crypto heists fund nukes \u2014 CNN",
     "ASIA", "REPORTED"),
    (28, "SAF CLAIMS 150 VEHICLES HIT", "Weekly toll in Kordofan, Blue Nile",
     "AFRICA", "CLAIM"),
    (29, "DELHI AIR TURNS VERY POOR", "AQI 311 \u2014 worst in 15 days",
     "ASIA", "CONFIRMED"),
    (30, "SOUTHERN CMS MEET IN DELHI", "Delimitation split widens",
     "ASIA", "CONFIRMED"),
    (31, "GERMANY \u201cUNDER ATTACK\u201d", "Sabotage, spying \u201caround the clock\u201d",
     "EUROPE", "REPORTED"),
    (32, "LEVERKUSEN BEAT DORTMUND", "2\u20131 ends unbeaten run",
     "EUROPE", "CONFIRMED"),
    (33, "RIAL HITS RECORD LOW", "Near 3 million per dollar",
     "MIDDLE EAST", "REPORTED"),
    (34, "ALASKA M7.4 QUAKE", "Tsunami sirens blare \u2014 no wave",
     "AMERICAS", "CONFIRMED"),
    (35, "EBOLA DEATHS PASS 6,000", "Ministry data: 6,025 dead \u2014 AP/AFP",
     "AFRICA", "REPORTED"),
]

# (big figure, label) — all official/announced figures from 29 Nov
BIG_NUMBERS = [
    ("79.5%", "Spain turnout"),
    ("184", "PP+Vox seats"),
    ("54.3%", "Swiss Yes vote"),
    ("13.8M", "Ecuador voters"),
    ("7.4", "Alaska quake (USGS)"),
    ("40\u201334", "France v S. Africa"),
]

# (time label, event label) — every time carries an explicit UTC reference
TIMELINE = [
    ("03:00 UTC", "Drone hits Odesa block"),
    ("11:00 UTC", "Swiss polls close"),
    ("15:05 UTC", "Zelensky interview out"),
    ("15:42 UTC", "Shenzhou-23 leaves Tiangong"),
    ("19:00 UTC", "Spain polls close"),
    ("21:21 UTC", "Shenzhou-23 lands in Gobi"),
]

DATE_CHECK_IN = "IN (29 Nov): all 35 stories above (#1\u201335)."
DATE_CHECK_OUT = ("OUT: 28 Nov \u2014 Victoria vote \u00b7 Macy's 100th \u00b7 LA quake "
                  "\u00b7 ITLOS 18\u20133 \u00b7 Black Friday $13.1bn \u00b7 30 Nov \u2014 Kim "
                  "visit announced \u00b7 S\u00e1nchez quits as PSOE chief \u00b7 3rd Hormuz "
                  "claim \u00b7 WHO Ebola Mon")

SOURCES = ("Reuters \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 Al Jazeera \u00b7 Xinhua \u00b7 CNN "
           "\u00b7 Le Monde \u00b7 The Times \u00b7 OPEC \u00b7 ISPR/Dawn \u00b7 CPCB "
           "\u00b7 CNE Ecuador \u00b7 ICC \u00b7 Sportradar \u00b7 Sudan Times \u00b7 USGS \u00b7 WHO/Kemenkes Kongo")

# map pins for heroes + panels #1-11: (number, lon, lat, label, region,
# label dx, label dy) — offsets spread the crowded Europe / Gulf labels
MAP_PINS = [
    (1, -3.7, 40.4, "Madrid", "EUROPE", -58, -5),
    (2, 30.5, 50.4, "Kyiv", "EUROPE", 10, -28),
    (3, 100.3, 40.9, "Dongfeng", "ASIA", 10, -5),
    (4, 16.4, 48.2, "Vienna", "MIDDLE EAST", 10, -16),
    (5, 56.5, 26.5, "Hormuz", "MIDDLE EAST", 10, 18),
    (6, 7.4, 46.9, "Bern", "EUROPE", -52, 16),
    (7, -0.3, 51.4, "London", "EUROPE", -58, -20),
    (8, 46.7, 24.7, "Riyadh", "MIDDLE EAST", -52, 24),
    (9, 51.5, 25.3, "Doha", "MIDDLE EAST", 10, 3),
    (10, 30.7, 46.5, "Odesa", "EUROPE", 14, 8),
    (11, 34.5, 31.5, "Gaza", "MIDDLE EAST", -38, 10),
]


# --- drawing helpers ---------------------------------------------------------
def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(draw, s, font, max_w):
    """Greedy word wrap to max_w pixels; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, s, font, max_w):
    """Shorten s with an ellipsis until it fits max_w."""
    if text_w(draw, s, font) <= max_w:
        return s
    while len(s) > 4 and text_w(draw, s + "\u2026", font) > max_w:
        s = s[:-1]
    return s + "\u2026"


def number_circle(draw, cx, cy, r, region, n):
    """Solid region-coloured circle, NO outline, white bold number."""
    col = REGION_COLORS[region]
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    f = fb(max(9, int(r * 0.95)))
    label = str(n)
    while text_w(draw, label, f) > r * 1.7 and f.size > 8:
        f = fb(f.size - 1)
    draw.text((cx, cy), label, font=f, fill=WHITE, anchor="mm")


def chip(draw, x, y, cert, size=8):
    """Certainty chip: pill coloured by certainty level, drawn at
    (x, y) top-left. Returns the chip width."""
    f = fb(size)
    tw = text_w(draw, cert, f)
    pad_x, pad_y = 5, 3
    w = int(tw + pad_x * 2)
    h = size + pad_y * 2 + 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4,
                           fill=CHIP_COLORS[cert])
    draw.text((x + pad_x, y + pad_y + 1), cert, font=f, fill=WHITE)
    return w


def title_with_chip(draw, x, y, title, cert, font, max_w, chip_size=8,
                    line_h=None):
    """Title in bold with the certainty chip right-aligned to x+max_w. If
    the title + chip do not fit on one line, the title wraps to two lines
    (the last line reserves room for the chip) and the chip sits at the
    right end of the last line. Returns the height used."""
    if line_h is None:
        line_h = font.size + 3
    f_chip = fb(chip_size)
    chip_w = int(text_w(draw, cert, f_chip)) + 10
    if text_w(draw, title, font) + 6 + chip_w <= max_w:
        draw.text((x, y), title, font=font, fill=INK)
        chip(draw, x + max_w - chip_w, y + 1, cert, size=chip_size)
        return line_h
    # wrap with a width that already reserves room for the chip, so the
    # last line always has space for it
    lines = wrap(draw, title, font, max_w - chip_w - 6)[:2]
    for i, line in enumerate(lines):
        draw.text((x, y + i * line_h), line, font=font, fill=INK)
    chip(draw, x + max_w - chip_w, y + (len(lines) - 1) * line_h + 1, cert,
         size=chip_size)
    return len(lines) * line_h


def sky(d, x, y, w, h, top, bottom):
    """Simple vertical sky gradient in bands (cheap, no per-pixel loop)."""
    bands = 12
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        y0 = y + int(h * i / bands)
        y1 = y + int(h * (i + 1) / bands)
        d.rectangle([x, y0, x + w, y1], fill=col)


def sun(d, cx, cy, r, col=(255, 214, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def stars(d, x, y, w, h, seed=7):
    import random
    rng = random.Random(seed)
    for _ in range(26):
        px = x + rng.randint(2, w - 3)
        py = y + rng.randint(2, int(h * 0.7))
        r = rng.choice([1, 1, 2])
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255))


# --- rich scene illustrations (one per hero / panel) --------------------------
def scene_spain(d, x, y, w, h):
    sky(d, x, y, w, h, (168, 205, 235), (232, 240, 246))
    # Spanish flag on a pole, left
    px, py = x + int(w * 0.10), y + int(h * 0.12)
    d.rectangle([px, py, px + 4, y + h - 6], fill=(90, 70, 50))
    fw, fh = int(w * 0.34), int(h * 0.30)
    d.rectangle([px + 4, py, px + 4 + fw, py + fh], fill=(170, 30, 25))
    d.rectangle([px + 4, py + fh // 3, px + 4 + fw, py + 2 * fh // 3],
                fill=(245, 205, 40))
    # rising bar chart, right — kept inside the illustration box
    bx = x + int(w * 0.62)
    base = y + h - 8
    bars = [(0.35, (31, 78, 156)), (0.60, (23, 114, 69)), (0.95, (179, 39, 30))]
    for i, (frac, col) in enumerate(bars):
        bw = int(w * 0.09)
        bh = int(h * 0.42 * frac)
        bx0 = bx + i * (bw + 5)
        d.rectangle([bx0, base - bh, bx0 + bw, base], fill=col)
    d.line([bx - 4, base, x + w - 4, base], fill=INK, width=2)
    # ballot box, centre
    bx0, by0 = x + int(w * 0.30), y + int(h * 0.58)
    bw, bh = int(w * 0.26), int(h * 0.30)
    d.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=(245, 244, 238),
                outline=(120, 120, 120), width=2)
    d.rectangle([bx0 + bw // 4, by0 + 4, bx0 + 3 * bw // 4, by0 + 8], fill=INK)
    d.polygon([(bx0 + bw // 2 - 6, by0 - 16), (bx0 + bw // 2 + 10, by0 - 22),
               (bx0 + bw // 2 + 14, by0 - 4), (bx0 + bw // 2 - 2, by0 - 2)],
              fill=(255, 255, 255), outline=(150, 150, 150))
    d.line([bx0 + 6, by0 + bh - 12, bx0 + bw - 6, by0 + bh - 12],
           fill=(179, 39, 30), width=3)


def scene_ceasefire(d, x, y, w, h):
    sky(d, x, y, w, h, (140, 190, 225), (215, 232, 240))
    sun(d, x + int(w * 0.82), y + int(h * 0.20), int(h * 0.10))
    # green field split by the front line
    gy = y + int(h * 0.62)
    d.rectangle([x, gy, x + w, y + h], fill=(96, 150, 80))
    d.rectangle([x, gy, x + w, gy + 4], fill=(70, 120, 60))
    for i in range(9):
        lx = x + int(w * (0.06 + i * 0.11))
        d.line([lx, gy + 10, lx + int(w * 0.06), gy + 10], fill=(255, 255, 255),
               width=3)
    # white flag on a pole at the line
    fx = x + int(w * 0.62)
    d.rectangle([fx, gy - int(h * 0.30), fx + 3, gy + 10], fill=(90, 70, 50))
    d.polygon([(fx + 3, gy - int(h * 0.30)), (fx + int(w * 0.20), gy - int(h * 0.24)),
               (fx + 3, gy - int(h * 0.18))], fill=(255, 255, 255),
              outline=(180, 180, 180))
    # white dove
    cx, cy = x + int(w * 0.38), y + int(h * 0.30)
    d.ellipse([cx - int(w * 0.16), cy - int(h * 0.07), cx + int(w * 0.16),
               cy + int(h * 0.07)], fill=(255, 255, 255))
    d.ellipse([cx + int(w * 0.10), cy - int(h * 0.11), cx + int(w * 0.20),
               cy - int(h * 0.02)], fill=(255, 255, 255))
    d.polygon([(cx + int(w * 0.19), cy - int(h * 0.07)),
               (cx + int(w * 0.26), cy - int(h * 0.05)),
               (cx + int(w * 0.19), cy - int(h * 0.03))], fill=(230, 140, 40))
    d.ellipse([cx - int(w * 0.10), cy - int(h * 0.20), cx + int(w * 0.08),
               cy - int(h * 0.04)], fill=(245, 245, 245))
    # olive branch
    bx0, by0 = x + int(w * 0.12), y + int(h * 0.46)
    d.line([bx0, by0, bx0 + int(w * 0.16), by0 - int(h * 0.08)], fill=(60, 110, 50),
           width=3)
    for i in range(3):
        lx = bx0 + int(w * (0.04 + i * 0.05))
        ly = by0 - int(h * (0.02 + i * 0.025))
        d.ellipse([lx, ly, lx + 10, ly + 5], fill=(70, 130, 60))


def scene_shenzhou(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 44))
    stars(d, x, y, w, h, seed=11)
    # crescent moon
    mx, my = x + int(w * 0.84), y + int(h * 0.16)
    d.ellipse([mx - 14, my - 14, mx + 14, my + 14], fill=(240, 235, 200))
    d.ellipse([mx - 6, my - 16, mx + 18, my + 12], fill=(12, 18, 44))
    # parachute canopy
    cx = x + w // 2
    cy = y + int(h * 0.30)
    rw, rh = int(w * 0.30), int(h * 0.20)
    d.pieslice([cx - rw, cy - rh, cx + rw, cy + rh], 180, 360, fill=(230, 90, 40))
    d.pieslice([cx - rw // 2, cy - rh, cx + rw // 2, cy + rh], 180, 360,
               fill=(245, 245, 245))
    d.line([cx - rw, cy, cx - 8, cy + int(h * 0.22)], fill=(220, 220, 220), width=2)
    d.line([cx + rw, cy, cx + 8, cy + int(h * 0.22)], fill=(220, 220, 220), width=2)
    d.line([cx, cy, cx, cy + int(h * 0.22)], fill=(220, 220, 220), width=2)
    # capsule
    cap_y = cy + int(h * 0.22)
    d.polygon([(cx - 12, cap_y), (cx + 12, cap_y), (cx + 8, cap_y + 16),
               (cx - 8, cap_y + 16)], fill=(200, 200, 205), outline=(120, 120, 130))
    d.rectangle([cx - 12, cap_y + 16, cx + 12, cap_y + 22], fill=(150, 60, 40))
    # desert dunes
    dy = y + int(h * 0.78)
    d.polygon([(x, dy + 14), (x + int(w * 0.25), dy - 8), (x + int(w * 0.55), dy + 6),
               (x + int(w * 0.80), dy - 10), (x + w, dy + 8), (x + w, y + h),
               (x, y + h)], fill=(190, 150, 95))
    d.polygon([(x, dy + 26), (x + int(w * 0.35), dy + 10),
               (x + int(w * 0.70), dy + 24), (x + w, dy + 14), (x + w, y + h),
               (x, y + h)], fill=(165, 125, 75))


def scene_opec(d, x, y, w, h):
    sky(d, x, y, w, h, (240, 210, 150), (250, 235, 200))
    sun(d, x + int(w * 0.80), y + int(h * 0.18), int(h * 0.11))
    gy = y + int(h * 0.72)
    d.rectangle([x, gy, x + w, y + h], fill=(205, 170, 110))
    # pumpjack silhouette
    px = x + int(w * 0.12)
    d.polygon([(px, gy), (px + 10, gy - int(h * 0.45)), (px + 26, gy - int(h * 0.45)),
               (px + 36, gy)], fill=(60, 55, 50))
    d.line([px + 18, gy - int(h * 0.45), px + int(w * 0.34), gy - int(h * 0.52)],
           fill=(60, 55, 50), width=5)
    d.line([px + int(w * 0.34), gy - int(h * 0.52), px + int(w * 0.34),
            gy - int(h * 0.28)], fill=(60, 55, 50), width=4)
    # oil barrels
    for i in range(3):
        bx0 = x + int(w * (0.52 + i * 0.14))
        by0 = gy - int(h * 0.26)
        bw, bh = int(w * 0.11), int(h * 0.26)
        d.rectangle([bx0, by0, bx0 + bw, gy], fill=(40, 40, 45))
        d.rectangle([bx0, by0 + bh // 3, bx0 + bw, by0 + bh // 3 + 3],
                    fill=(90, 90, 95))
        d.rectangle([bx0, by0 + 2 * bh // 3, bx0 + bw, by0 + 2 * bh // 3 + 3],
                    fill=(90, 90, 95))
    # red deadlock cross over the barrels
    cx, cy = x + int(w * 0.66), gy - int(h * 0.13)
    r = int(h * 0.20)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(179, 39, 30), width=5)
    d.line([cx - int(r * 0.7), cy - int(r * 0.7), cx + int(r * 0.7),
            cy + int(r * 0.7)], fill=(179, 39, 30), width=5)


def scene_hormuz(d, x, y, w, h):
    sky(d, x, y, w, h, (150, 195, 225), (210, 228, 238))
    # sea
    sy = y + int(h * 0.45)
    d.rectangle([x, sy, x + w, y + h], fill=(38, 110, 160))
    for i in range(4):
        wy = sy + int(h * (0.10 + i * 0.12))
        for j in range(3):
            wx = x + int(w * (0.08 + j * 0.32))
            d.arc([wx, wy, wx + int(w * 0.16), wy + 12], 180, 360,
                  fill=(255, 255, 255), width=2)
    # tanker
    hx = x + int(w * 0.08)
    hy = sy + int(h * 0.10)
    hw, hh = int(w * 0.62), int(h * 0.22)
    d.polygon([(hx, hy), (hx + hw, hy), (hx + hw - 12, hy + hh), (hx + 6, hy + hh)],
              fill=(30, 30, 38))
    d.rectangle([hx + int(hw * 0.62), hy - int(h * 0.16), hx + int(hw * 0.92),
                 hy], fill=(240, 240, 240))
    for i in range(3):
        cx0 = hx + int(hw * (0.08 + i * 0.17))
        d.rectangle([cx0, hy - int(h * 0.10), cx0 + int(w * 0.12),
                     hy - 2], fill=(179, 39, 30) if i % 2 == 0 else (31, 78, 156))
    # spiky mines
    for mx, my, mr in [(0.80, 0.62, 9), (0.88, 0.78, 7), (0.72, 0.82, 6)]:
        cx, cy = x + int(w * mx), y + int(h * my)
        for ang in range(0, 360, 45):
            import math
            a = math.radians(ang)
            d.line([cx + int(mr * 0.7 * math.cos(a)), cy + int(mr * 0.7 * math.sin(a)),
                    cx + int(mr * 1.5 * math.cos(a)), cy + int(mr * 1.5 * math.sin(a))],
                   fill=(20, 20, 20), width=2)
        d.ellipse([cx - mr, cy - mr, cx + mr, cy + mr], fill=(25, 25, 25))
    # small drone in the sky
    dx, dy = x + int(w * 0.78), y + int(h * 0.16)
    d.line([dx - 12, dy - 6, dx + 12, dy + 6], fill=(40, 40, 40), width=3)
    d.line([dx - 12, dy + 6, dx + 12, dy - 6], fill=(40, 40, 40), width=3)
    d.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(40, 40, 40))
    d.ellipse([dx - 14, dy - 8, dx - 10, dy - 4], fill=(179, 39, 30))
    d.ellipse([dx + 10, dy + 4, dx + 14, dy + 8], fill=(23, 114, 69))


def scene_swiss(d, x, y, w, h):
    sky(d, x, y, w, h, (160, 200, 230), (225, 235, 242))
    # snow-capped mountains
    gy = y + int(h * 0.66)
    for mx, mh, col in [(0.05, 0.42, (120, 140, 165)), (0.30, 0.55, (95, 115, 145)),
                        (0.62, 0.40, (120, 140, 165))]:
        ax = x + int(w * mx)
        aw = int(w * 0.42)
        d.polygon([(ax, gy), (ax + aw // 2, gy - int(h * mh)), (ax + aw, gy)],
                  fill=col)
        d.polygon([(ax + aw // 2 - 12, gy - int(h * mh) + 12),
                   (ax + aw // 2, gy - int(h * mh)),
                   (ax + aw // 2 + 12, gy - int(h * mh) + 12)],
                  fill=(255, 255, 255))
    d.rectangle([x, gy, x + w, y + h], fill=(110, 160, 100))
    # Swiss flag on a pole
    px = x + int(w * 0.16)
    d.rectangle([px, y + int(h * 0.14), px + 4, gy + 8], fill=(90, 70, 50))
    fx, fy = px + 4, y + int(h * 0.14)
    fw, fh = int(w * 0.26), int(h * 0.26)
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=(200, 25, 25))
    d.rectangle([fx + fw // 2 - 4, fy + 5, fx + fw // 2 + 4, fy + fh - 5],
                fill=(255, 255, 255))
    d.rectangle([fx + 5, fy + fh // 2 - 4, fx + fw - 5, fy + fh // 2 + 4],
                fill=(255, 255, 255))
    # ballot box with green check
    bx0, by0 = x + int(w * 0.56), gy - int(h * 0.24)
    bw, bh = int(w * 0.28), int(h * 0.24)
    d.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=(245, 244, 238),
                outline=(120, 120, 120), width=2)
    d.rectangle([bx0 + bw // 4, by0 + 4, bx0 + 3 * bw // 4, by0 + 8], fill=INK)
    d.line([bx0 + 8, by0 + bh // 2, bx0 + bw // 2 - 2, by0 + bh - 10],
           fill=(23, 114, 69), width=4)
    d.line([bx0 + bw // 2 - 2, by0 + bh - 10, bx0 + bw - 8, by0 + 10],
           fill=(23, 114, 69), width=4)


def scene_rugby(d, x, y, w, h):
    # green pitch with yard lines
    d.rectangle([x, y, x + w, y + h], fill=(52, 130, 70))
    for i in range(1, 5):
        lx = x + int(w * i / 5)
        d.line([lx, y, lx, y + h], fill=(255, 255, 255), width=2)
    d.ellipse([x + int(w * 0.42), y + int(h * 0.30), x + int(w * 0.58),
               y + int(h * 0.70)], outline=(255, 255, 255), width=2)
    # goalposts
    gx = x + int(w * 0.68)
    gy = y + int(h * 0.55)
    d.line([gx, gy - int(h * 0.42), gx, gy], fill=(255, 255, 255), width=4)
    d.line([gx - int(w * 0.12), gy - int(h * 0.42), gx + int(w * 0.12),
            gy - int(h * 0.42)], fill=(255, 255, 255), width=4)
    d.line([gx - int(w * 0.12), gy - int(h * 0.42), gx - int(w * 0.12),
            gy - int(h * 0.58)], fill=(255, 255, 255), width=3)
    d.line([gx + int(w * 0.12), gy - int(h * 0.42), gx + int(w * 0.12),
            gy - int(h * 0.58)], fill=(255, 255, 255), width=3)
    # rugby ball
    bx, by = x + int(w * 0.22), y + int(h * 0.62)
    d.ellipse([bx - 26, by - 14, bx + 26, by + 14], fill=(150, 95, 55))
    d.line([bx - 26, by, bx + 26, by], fill=(255, 255, 255), width=2)
    d.line([bx - 6, by - 12, bx - 6, by + 12], fill=(255, 255, 255), width=2)
    d.line([bx + 6, by - 12, bx + 6, by + 12], fill=(255, 255, 255), width=2)
    # gold trophy
    tx, ty = x + int(w * 0.45), y + int(h * 0.16)
    d.polygon([(tx - 12, ty), (tx + 12, ty), (tx + 8, ty + 18), (tx - 8, ty + 18)],
              fill=(230, 185, 60))
    d.rectangle([tx - 4, ty + 18, tx + 4, ty + 26], fill=(200, 160, 40))
    d.rectangle([tx - 10, ty + 26, tx + 10, ty + 30], fill=(200, 160, 40))
    d.arc([tx - 20, ty - 2, tx - 8, ty + 12], 90, 270, fill=(230, 185, 60), width=3)
    d.arc([tx + 8, ty - 2, tx + 20, ty + 12], 270, 90, fill=(230, 185, 60), width=3)
    # scoreboard
    sx, sy = x + int(w * 0.66), y + int(h * 0.10)
    d.rectangle([sx, sy, sx + int(w * 0.28), sy + 20], fill=(20, 20, 28))
    d.text((sx + int(w * 0.14), sy + 10), "40\u201334", font=fb(13), fill=WHITE,
           anchor="mm")


def scene_troops(d, x, y, w, h):
    sky(d, x, y, w, h, (170, 205, 235), (235, 240, 245))
    # transport plane
    px, py = x + int(w * 0.55), y + int(h * 0.18)
    d.ellipse([px, py, px + int(w * 0.34), py + 12], fill=(120, 125, 135))
    d.polygon([(px + int(w * 0.30), py + 2), (px + int(w * 0.42), py - 8),
               (px + int(w * 0.40), py + 8)], fill=(100, 105, 115))
    d.polygon([(px + int(w * 0.10), py + 10), (px + int(w * 0.16), py + 22),
               (px + int(w * 0.22), py + 10)], fill=(100, 105, 115))
    d.ellipse([px + 4, py + 2, px + 12, py + 9], fill=(200, 225, 240))
    # ground
    gy = y + int(h * 0.55)
    d.rectangle([x, gy, x + w, y + h], fill=(190, 175, 140))
    # two flags: Pakistan (left), Saudi (right)
    for fx, green, white_cres in [(0.10, (20, 90, 50), True),
                                  (0.58, (0, 110, 60), False)]:
        pole = x + int(w * fx)
        d.rectangle([pole, y + int(h * 0.28), pole + 4, gy + 6], fill=(90, 70, 50))
        fw, fh = int(w * 0.24), int(h * 0.20)
        d.rectangle([pole + 4, y + int(h * 0.28), pole + 4 + fw,
                     y + int(h * 0.28) + fh], fill=green)
        if white_cres:
            d.rectangle([pole + 4, y + int(h * 0.28), pole + 4 + int(fw * 0.22),
                         y + int(h * 0.28) + fh], fill=(255, 255, 255))
            cx, cy = pole + 4 + int(fw * 0.60), y + int(h * 0.28) + fh // 2
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 255, 255))
            d.ellipse([cx - 5, cy - 9, cx + 11, cy + 9], fill=green)
        else:
            d.line([pole + 10, y + int(h * 0.28) + fh // 2 - 3,
                    pole + fw - 4, y + int(h * 0.28) + fh // 2 - 3],
                   fill=(255, 255, 255), width=3)
            d.line([pole + 10, y + int(h * 0.28) + fh // 2 + 4,
                    pole + fw - 4, y + int(h * 0.28) + fh // 2 + 4],
                   fill=(255, 255, 255), width=3)
    # marching soldiers (simple silhouettes)
    for i in range(3):
        sx = x + int(w * (0.36 + i * 0.09))
        sy = gy + 4
        d.ellipse([sx - 5, sy, sx + 5, sy + 8], fill=(70, 70, 60))  # helmet
        d.rectangle([sx - 5, sy + 8, sx + 5, sy + 18], fill=(85, 95, 60))
        d.line([sx - 4, sy + 18, sx - 4, sy + 26], fill=(70, 70, 60), width=3)
        d.line([sx + 4, sy + 18, sx + 4, sy + 26], fill=(70, 70, 60), width=3)


def scene_f1(d, x, y, w, h):
    sky(d, x, y, w, h, (150, 195, 228), (220, 232, 240))
    # track
    ty = y + int(h * 0.58)
    d.rectangle([x, ty, x + w, y + h], fill=(52, 52, 58))
    d.line([x, ty + 8, x + w, ty + 8], fill=(255, 255, 255), width=2)
    for i in range(8):
        cx0 = x + int(w * i / 8)
        d.rectangle([cx0, ty + int(h * 0.30), cx0 + int(w / 16), ty + int(h * 0.36)],
                    fill=(179, 39, 30) if i % 2 == 0 else (255, 255, 255))
    # checkered flag
    fx, fy = x + int(w * 0.78), y + int(h * 0.10)
    d.rectangle([fx, fy, fx + 3, fy + int(h * 0.42)], fill=(90, 70, 50))
    for r in range(3):
        for c in range(4):
            col = (20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + 3 + c * 9, fy + r * 9, fx + 3 + (c + 1) * 9,
                         fy + (r + 1) * 9], fill=col)
    # F1 car
    cx, cy = x + int(w * 0.38), ty + int(h * 0.12)
    d.polygon([(cx - int(w * 0.30), cy + 8), (cx - int(w * 0.28), cy - 2),
               (cx - int(w * 0.05), cy - 8), (cx + int(w * 0.10), cy - 6),
               (cx + int(w * 0.28), cy + 2), (cx + int(w * 0.30), cy + 8)],
              fill=(200, 30, 30))
    d.polygon([(cx + int(w * 0.16), cy - 6), (cx + int(w * 0.30), cy - 14),
               (cx + int(w * 0.30), cy - 4)], fill=(160, 20, 20))  # rear wing
    d.ellipse([cx - int(w * 0.24), cy + 2, cx - int(w * 0.12), cy + 14],
              fill=(20, 20, 20))
    d.ellipse([cx + int(w * 0.10), cy + 2, cx + int(w * 0.22), cy + 14],
              fill=(20, 20, 20))
    d.ellipse([cx - int(w * 0.24) + 4, cy + 6, cx - int(w * 0.12) - 4, cy + 10],
              fill=(150, 150, 150))
    d.ellipse([cx + int(w * 0.10) + 4, cy + 6, cx + int(w * 0.22) - 4, cy + 10],
              fill=(150, 150, 150))
    # speed lines
    for i, ly in enumerate([0.18, 0.30, 0.44]):
        d.line([x + int(w * 0.06), y + int(h * ly),
                x + int(w * 0.20), y + int(h * ly)], fill=(255, 255, 255), width=2)


def scene_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 20, 44))
    stars(d, x, y, w, h, seed=23)
    # city skyline with lit windows
    gy = y + int(h * 0.66)
    bx = x
    import random
    rng = random.Random(5)
    while bx < x + w - 10:
        bw = rng.randint(16, 30)
        bh = rng.randint(int(h * 0.16), int(h * 0.30))
        d.rectangle([bx, gy - bh, bx + bw, y + h], fill=(28, 30, 48))
        for wy in range(gy - bh + 6, gy - 4, 10):
            for wx in range(bx + 4, bx + bw - 4, 9):
                if rng.random() < 0.45:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 210, 90))
        bx += bw + 3
    # quadcopter drones
    for dx, dy, s in [(0.22, 0.20, 1.0), (0.55, 0.12, 0.8), (0.80, 0.28, 1.1),
                      (0.38, 0.38, 0.7)]:
        cx, cy = x + int(w * dx), y + int(h * dy)
        r = int(11 * s)
        d.line([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=(160, 160, 170),
               width=2)
        d.line([cx - r, cy + r // 2, cx + r, cy - r // 2], fill=(160, 160, 170),
               width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(200, 200, 210))
        d.ellipse([cx - r - 2, cy - r // 2 - 2, cx - r + 2, cy - r // 2 + 2],
                  fill=(179, 39, 30))
        d.ellipse([cx + r - 2, cy + r // 2 - 2, cx + r + 2, cy + r // 2 + 2],
                  fill=(23, 180, 90))


def scene_isf(d, x, y, w, h):
    sky(d, x, y, w, h, (165, 200, 230), (228, 236, 242))
    # building blocks in the background
    gy = y + int(h * 0.64)
    d.rectangle([x + int(w * 0.06), gy - int(h * 0.30), x + int(w * 0.30), gy],
                fill=(200, 190, 170))
    d.rectangle([x + int(w * 0.72), gy - int(h * 0.36), x + int(w * 0.94), gy],
                fill=(190, 180, 160))
    for wy in range(gy - int(h * 0.26), gy - 6, 12):
        for wx in range(x + int(w * 0.08), x + int(w * 0.28), 12):
            d.rectangle([wx, wy, wx + 6, wy + 8], fill=(90, 85, 75))
    d.rectangle([x, gy, x + w, y + h], fill=(150, 140, 120))
    # white gate / archway
    gx = x + int(w * 0.36)
    gw = int(w * 0.28)
    d.rectangle([gx, gy - int(h * 0.42), gx + 8, gy + 4], fill=(255, 255, 255))
    d.rectangle([gx + gw - 8, gy - int(h * 0.42), gx + gw, gy + 4],
                fill=(255, 255, 255))
    d.rectangle([gx, gy - int(h * 0.42), gx + gw, gy - int(h * 0.42) + 8],
                fill=(255, 255, 255))
    # white flag with blue emblem on the gate
    d.rectangle([gx + gw // 2 - 1, gy - int(h * 0.42) - int(h * 0.16),
                 gx + gw // 2 + 1, gy - int(h * 0.42)], fill=(90, 70, 50))
    d.polygon([(gx + gw // 2 + 1, gy - int(h * 0.42) - int(h * 0.16)),
               (gx + gw // 2 + int(w * 0.12), gy - int(h * 0.42) - int(h * 0.12)),
               (gx + gw // 2 + 1, gy - int(h * 0.42) - int(h * 0.08))],
              fill=(255, 255, 255), outline=(31, 78, 156))
    # blue helmets in a row
    for i in range(3):
        hx = x + int(w * (0.42 + i * 0.10))
        hy = gy + int(h * 0.10)
        d.ellipse([hx - 9, hy - 8, hx + 9, hy + 6], fill=(70, 130, 200))
        d.rectangle([hx - 9, hy + 2, hx + 9, hy + 6], fill=(50, 110, 180))
        d.rectangle([hx - 5, hy + 6, hx + 5, hy + 20], fill=(60, 90, 130))


SCENES = {
    "spain": scene_spain,
    "ceasefire": scene_ceasefire,
    "shenzhou": scene_shenzhou,
    "opec": scene_opec,
    "hormuz": scene_hormuz,
    "swiss": scene_swiss,
    "rugby": scene_rugby,
    "troops": scene_troops,
    "f1": scene_f1,
    "drones": scene_drones,
    "isf": scene_isf,
}


# --- world map ---------------------------------------------------------------
def project(lon, lat, mx, my, mw, mh):
    px = mx + (lon + 180.0) / 360.0 * mw
    py = my + (90.0 - lat) / 150.0 * mh
    return px, py


def draw_map(d, mx, my, mw, mh):
    d.rectangle([mx, my, mx + mw, my + mh], fill=OCEAN)
    for poly in LAND_POLYS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=LAND_TAN)
    for hole in LAND_HOLES:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in hole]
        d.polygon(pts, fill=OCEAN)
    d.rectangle([mx, my, mx + mw, my + mh], outline=(150, 170, 185), width=1)
    f_lab = fb(9)
    for n, lon, lat, label, region, ldx, ldy in MAP_PINS:
        px, py = project(lon, lat, mx, my, mw, mh)
        col = REGION_COLORS[region]
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=col,
                  outline=WHITE, width=1)
        d.text((px, py), str(n), font=fb(8), fill=WHITE, anchor="mm")
        lx, ly = px + 10 + ldx, py - 5 + ldy
        # white halo so the label reads over land and sea
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            d.text((lx + ox, ly + oy), label, font=f_lab, fill=WHITE)
        d.text((lx, ly), label, font=f_lab, fill=INK)


# --- page layout -------------------------------------------------------------
def draw_masthead(d):
    d.text((MARGIN, 8), "THE WORLD IN ONE DAY", font=fb(12), fill=RED)
    d.text((W - MARGIN, 8), COUNTS_STR, font=fb(12), fill=INK, anchor="ra")
    d.line([MARGIN, 21, W - MARGIN, 21], fill=GREY_LINE, width=1)
    size = 46
    f = fb(size)
    while text_w(d, DATE_STR, f) > 980 and size > 30:
        size -= 1
        f = fb(size)
    d.text((W // 2, 48), DATE_STR, font=f, fill=NAVY, anchor="mm")
    # region key row: six equal coloured boxes with small gaps, spanning
    # the full width
    f_key = fb(9)
    gap = 4
    bw = (CONTENT_W - 5 * gap) / 6
    for i, region in enumerate(REGION_ORDER):
        col = REGION_COLORS[region]
        x0 = MARGIN + round(i * (bw + gap))
        x1 = x0 + round(bw)
        d.rounded_rectangle([x0, 73, x1, 87], radius=3, fill=col)
        d.text(((x0 + x1) // 2, 80), region, font=f_key, fill=WHITE,
               anchor="mm")


def draw_hero(d, hero, x, y, w, card_h):
    n, title, sub, region, cert, scene_name, why = hero
    d.rounded_rectangle([x, y, x + w, y + card_h], radius=4,
                        outline=GREY_LINE, width=1)
    pad = 6
    ix, iy, iw, ih = x + pad, y + pad, w - 2 * pad, 112
    d.rectangle([ix - 1, iy - 1, ix + iw + 1, iy + ih + 1], outline=GREY_LINE,
                width=1)
    SCENES[scene_name](d, ix, iy, iw, ih)
    number_circle(d, ix + 14, iy + 56, 13, region, n)
    th = title_with_chip(d, ix, iy + ih + 6, title, cert, fb(14), iw,
                         chip_size=8, line_h=17)
    d.text((ix, iy + ih + 9 + th), fit_text(d, sub, fr(11), iw),
           font=fr(11), fill=GREY_TEXT)
    for i, line in enumerate(wrap(d, why, fr(10), iw)[:2]):
        d.text((ix, iy + ih + 25 + th + i * 12), line, font=fr(10), fill=INK)


def draw_panel(d, panel, x, y, w, card_h):
    n, title, sub, region, cert, scene_name = panel
    d.rounded_rectangle([x, y, x + w, y + card_h], radius=4,
                        outline=GREY_LINE, width=1)
    pad = 6
    ix, iy, iw, ih = x + pad, y + pad, w - 2 * pad, 58
    d.rectangle([ix - 1, iy - 1, ix + iw + 1, iy + ih + 1], outline=GREY_LINE,
                width=1)
    SCENES[scene_name](d, ix, iy, iw, ih)
    number_circle(d, ix + 12, iy + 29, 11, region, n)
    th = title_with_chip(d, ix, iy + ih + 5, title, cert, fb(12), iw,
                         chip_size=8, line_h=15)
    d.text((ix, iy + ih + 7 + th), fit_text(d, sub, fr(9), iw),
           font=fr(9), fill=GREY_TEXT)


def draw_supporting(d, stories, x, y, w):
    for i, (n, title, sub, region, cert) in enumerate(stories):
        sy = y + i * 26
        number_circle(d, x + 9, sy + 10, 9, region, n)
        title_with_chip(d, x + 22, sy + 1, title, cert, fb(10), w - 22,
                        chip_size=7)
        d.text((x + 22, sy + 13), fit_text(d, sub, fr(8), w - 22), font=fr(8),
               fill=GREY_TEXT)


def draw_map_column(d, x, y, w):
    d.text((x, y), "WHERE IT HAPPENED", font=fb(12), fill=INK)
    mx, my, mw, mh = x, y + 20, w, 185
    draw_map(d, mx, my, mw, mh)
    d.text((x + w // 2, my + mh + 6), "Pin mark heroes and panels #1-11",
           font=fr(9), fill=GREY_TEXT, anchor="ma")
    # certainty as horizontal rows inside a tinted box
    cert_text = " • ".join(
        f"{label} {desc}" for label, desc in CERT_LEGEND)
    lines = wrap(d, cert_text, fr(8), w - 16)
    lx, ly, lw, lh = x, my + mh + 24, w, 20 + len(lines) * 11 + 8
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=LEGEND_FILL,
                outline=LEGEND_OUTLINE, width=1)
    d.text((lx + 8, ly + 6), "CERTAINTY", font=fb(10), fill=INK)
    for j, line in enumerate(lines):
        d.text((lx + 8, ly + 20 + j * 11), line, font=fr(8), fill=INK)


def draw_bottom(d):
    d.line([MARGIN, 872, W - MARGIN, 872], fill=GREY_LINE, width=1)
    # big-numbers strip
    d.rectangle([MARGIN, 874, W - MARGIN, 906], fill=STRIP_BG)
    seg = CONTENT_W / 6
    for i, (num, label) in enumerate(BIG_NUMBERS):
        cx = MARGIN + seg * (i + 0.5)
        d.text((cx, 880), num, font=fb(16), fill=NAVY, anchor="ma")
        d.text((cx, 898), label, font=fr(8), fill=GREY_TEXT, anchor="ma")
    # UTC timeline, categorical spacing
    d.line([MARGIN, 924, W - MARGIN, 924], fill=GREY_LINE, width=1)
    for i, (t, label) in enumerate(TIMELINE):
        cx = MARGIN + seg * (i + 0.5)
        d.ellipse([cx - 4, 920, cx + 4, 928], fill=NAVY)
        d.text((cx, 907), t, font=fb(10), fill=NAVY, anchor="ma")
        for j, line in enumerate(wrap(d, label, fr(9), int(seg) - 8)[:2]):
            d.text((cx, 931 + j * 10), line, font=fr(9), fill=INK, anchor="ma")
    # DATE CHECK box
    d.rectangle([MARGIN, 944, W - MARGIN, 1002], outline=INK, width=1)
    d.text((MARGIN + 8, 949), "DATE CHECK", font=fb(11), fill=INK)
    d.text((MARGIN + 8, 964), fit_text(d, DATE_CHECK_IN, fr(9), CONTENT_W - 16),
           font=fr(9), fill=INK)
    d.text((MARGIN + 8, 978), fit_text(d, DATE_CHECK_OUT, fr(9), CONTENT_W - 16),
           font=fr(9), fill=INK)
    # sources
    d.text((W // 2, 1010), "Sources: " + SOURCES, font=fr(8), fill=GREY_TEXT,
           anchor="ma")


def build(path):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    gutter = 6
    for i, hero in enumerate(HEROES):
        x0 = MARGIN + round(i * (CONTENT_W + gutter) / 3)
        x1 = MARGIN + round((i + 1) * (CONTENT_W + gutter) / 3) - gutter
        draw_hero(d, hero, x0, 90, x1 - x0, 208)
    for row in range(2):
        for col in range(4):
            panel = PANELS[row * 4 + col]
            x0 = MARGIN + round(col * (CONTENT_W + gutter) / 4)
            x1 = MARGIN + round((col + 1) * (CONTENT_W + gutter) / 4) - gutter
            draw_panel(d, panel, x0, 304 + row * 126, x1 - x0, 120)
    draw_map_column(d, MARGIN, 560, 324)
    draw_supporting(d, SUPPORTING[:12], 348, 560, 326)
    draw_supporting(d, SUPPORTING[12:], 682, 560, 326)
    draw_bottom(d)
    img.save(path, "PNG")
    return path


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    build(out)
    print("wrote", out)

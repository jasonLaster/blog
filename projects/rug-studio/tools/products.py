"""Package color-managed Wayfair assets from the original reference folder."""
from pathlib import Path
from PIL import Image,ImageCms
from io import BytesIO
root=Path(__file__).resolve().parents[1]
out=root/'rug-studio/dist/products'
src=Path.home()/'dining-rug-studio-v4/ref'
for k in ['navy','charcoal','gray','tan']:
    for no in [5,0,1]:
        im=Image.open(src/f'{k}_{no}.jpg')
        icc=im.info.get('icc_profile')
        im=im.convert('RGB')
        if icc:im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(BytesIO(icc)),ImageCms.createProfile('sRGB'),outputMode='RGB')
        im.thumbnail((1180,1180),Image.Resampling.LANCZOS)
        im.save(out/f'{k}-{no}.webp',quality=89,method=5)

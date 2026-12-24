"""The valley behind the exit: cuts the picture of the user (Gemini) to the card of the C++ (1700 x 300 units, z 50..350, inside its lane).
1240 units = one picture wide, its mirror image goes on after it; the meadow in front ends at z 82 = line 680 of the picture."""
from PIL import Image
D='Saved/ChatRoles/intro_art/'; v=Image.open(D+'gemini_valley.jpg').convert('RGB'); KX,KY=2000/1240,1.95
wide=Image.new('RGB',(4000,857)); wide.paste(v,(0,0)); wide.paste(v.transpose(Image.FLIP_LEFT_RIGHT),(2000,0))
top=int(680-(350-82)*KY); w,h=int(1700*KX),int(300*KY); out=Image.new('RGB',(w,h),(120,180,70)); out.paste(wide.crop((0,top,w,857)),(0,0))
Image.blend(out,Image.new('RGB',out.size,(206,232,246)),.10).resize((2048,512),Image.LANCZOS).save(D+'T_TD_View.png'); print(top,w,h)

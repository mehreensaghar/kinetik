// A theme = palette + type + backdrop. Project overrides go in reel.json meta.themeOverrides.
export const THEMES={
 'paper-grid':{ // clean light grid, dark top/bottom edges, grotesk + italic serif, one glowing accent
  ink:'#161616',bg:'#ECEBE8',accent:'#F29A12',accent2:'#4A16A6',accent3:'#A8CF45',mark:'#F9D66B',paper:'#FBFAF6',chip:'#161616',chipink:'#fff',
  sans:'Inter Tight',serif:'Playfair Display',backdrop:'grid',edge:'rgba(20,20,20,.62)',grain:.05,caption:'#161616'},
 'collage':{ // charcoal table, halftone cutouts, torn paper slabs
  ink:'#F4F0E6',bg:'#232322',accent:'#D2352B',accent2:'#E8B23A',accent3:'#3C7A78',mark:'#D2352B',paper:'#F3EEE1',slabink:'#1d1a17',chip:'#F3EEE1',chipink:'#1d1a17',
  sans:'Archivo Black',serif:'IM Fell English',serifw:400,backdrop:'dots',edge:'rgba(0,0,0,.6)',grain:.11,twos:true,caption:'#F4F0E6'},
 'studio':{ // presenter look: warm wall, tight black grotesk, solid disc behind the person
  ink:'#121212',bg:'#E9E6DA',accent:'#E9511D',accent2:'#121212',accent3:'#C9C5B4',mark:'#FFB489',paper:'#FBFAF4',chip:'#121212',chipink:'#fff',
  sans:'Inter Tight',serif:'Instrument Serif',serifw:400,backdrop:'grid',edge:'rgba(20,20,20,.28)',grain:.04,caption:'#fff',captionShadow:true},
 'night':{ // dark, high contrast, one neon accent
  ink:'#F5F5F2',bg:'#0C0D10',accent:'#C8FF3E',accent2:'#6E5BFF',accent3:'#FF6A3D',mark:'#6E5BFF',paper:'#F5F5F2',slabink:'#0C0D10',chip:'#F5F5F2',chipink:'#0C0D10',
  sans:'Anton',serif:'Instrument Serif',serifw:400,backdrop:'spot',edge:'rgba(0,0,0,.75)',grain:.08,caption:'#F5F5F2'},
};

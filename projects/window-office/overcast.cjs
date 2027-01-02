const {build,images}=require('./studio.cjs'), fs=require('fs');
images.splice(0,images.length,...images.filter(i=>i.key.endsWith('-0-0')));
const html=build(true).replace('</style>','.Lighting,.Camera{display:none}</style>');
fs.writeFileSync('Window-Overcast.html',html);

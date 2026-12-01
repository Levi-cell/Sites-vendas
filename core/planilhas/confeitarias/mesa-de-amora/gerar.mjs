import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const companyDir = path.dirname(fileURLToPath(import.meta.url));
const productDir = path.resolve(process.argv[2] ?? path.join(companyDir, 'privado'));
const workDir = path.resolve(process.argv[3] ?? path.join(productDir, 'conferencia'));
await fs.mkdir(productDir, { recursive: true });
await fs.mkdir(workDir, { recursive: true });
const book = Workbook.create();
const prices = book.worksheets.add('Preços');
const settings = book.worksheets.add('Ajustes');
const sheets = book.worksheets.add('Fichas');
const supplies = book.worksheets.add('Insumos');
const colors = { ink: '#422B31', plum: '#642D46', light: '#FBF4E3', input: '#624211', rule: '#DECBD2', label: '#6B5159', result: '#F5EAF0', white: '#FFFFFF' };
const currency = '"R$" #,##0.00';
const precision = '"R$" #,##0.0000';
const quantity = 'General';
const ingredients = [
  ['Leite condensado','g',395,6.80], ['Creme de leite','g',200,3.60],
  ['Cacau em pó','g',200,18], ['Manteiga','g',200,11], ['Granulado','g',500,14],
  ['Coco ralado','g',100,5.50], ['Açúcar','g',1000,5], ['Fubá','g',500,4],
  ['Farinha de trigo','g',1000,6], ['Ovo','un',12,12], ['Leite','ml',1000,5],
  ['Óleo','ml',900,8], ['Fermento químico','g',100,5],
];
const examples = [
  {name:'Brigadeiro de cacau',yield:25,minutes:45,pack:.14,lines:[[1,395],[2,100],[3,25],[4,8],[5,70]]},
  {name:'Beijinho de coco',yield:24,minutes:40,pack:.14,lines:[[1,395],[2,60],[6,90],[4,8],[7,20]]},
  {name:'Bolo de fubá (fatia)',yield:12,minutes:35,pack:.55,lines:[[8,200],[9,120],[7,160],[10,3],[11,200],[12,80],[13,12]]},
];
const first = 8;
const productCount = 12;
const linesPerProduct = 12;
const ingredientCount = 40;
const lastPrice = first + productCount - 1;
const lastItem = first + ingredientCount - 1;
const lastLine = first + linesPerProduct * productCount - 1;

function cell(sheet, ref, value) { sheet.getRange(ref).values = [[value]]; }
function merged(sheet, ref, value) { const rg = sheet.getRange(ref); rg.merge(); cell(sheet,ref.split(':')[0],value); return rg; }
function formula(sheet, ref, value) { sheet.getRange(ref).formulas = [[value]]; }
function sequence(sheet, col, start, end, builder) {
  sheet.getRange(`${col}${start}:${col}${end}`).formulas = Array.from({length:end-start+1}, (_,n)=>[builder(start+n)]);
}
function base(sheet, lastCol, lastRow, widths, title, subtitle) {
  sheet.showGridLines = false;
  const zone = sheet.getRange(`A1:${lastCol}${lastRow}`);
  zone.format.font = { name:'Arial', size:10, color:colors.ink };
  zone.format.verticalAlignment = 'center';
  zone.format.rowHeightPx = 26;
  widths.forEach((width,i)=>{sheet.getCell(0,i).format.columnWidthPx=width;});
  sheet.getRange('A1').format.rowHeightPx = 10;
  const heading = merged(sheet,`A2:${lastCol}2`,title);
  heading.format.font = {name:'Arial',size:16,color:colors.plum,bold:true};
  heading.format.rowHeightPx = 36;
  heading.format.borders = {bottom:{style:'thin',color:colors.rule}};
  const sub = merged(sheet,`A3:${lastCol}3`,subtitle);
  sub.format.font = {name:'Arial',size:10,color:colors.label,italic:true};
  sub.format.rowHeightPx = 27;
}
function header(sheet,ref,labels) {
  const rg = sheet.getRange(ref);rg.values=[labels];rg.format.fill=colors.plum;
  rg.format.font={name:'Arial',size:10,bold:true,color:colors.white};rg.format.wrapText=true;
  rg.format.horizontalAlignment='center';rg.format.rowHeightPx=39;
}
function input(sheet,ref) {const rg=sheet.getRange(ref);rg.format.fill=colors.light;rg.format.font.color=colors.input;}
function statusFormat(sheet,ref,anchor,good) {
  sheet.getRange(ref).conditionalFormats.add('expression',{formula:`AND(${anchor}<>"",${anchor}<>"${good}")`,format:{fill:'#F9DCD7',font:{color:'#9E342E',bold:true}}});
}
function band(sheet,ref,caption) {const rg=merged(sheet,ref,caption);rg.format.font={name:'Arial',size:10,bold:true,color:colors.plum};rg.format.fill=colors.result;rg.format.rowHeightPx=26;}
function numerics(sheet,ref,min,kind='decimal') { sheet.getRange(ref).dataValidation={rule:{type:kind,operator:'greaterThanOrEqual',formula1:min}}; }

base(settings,'D',23,[290,135,260,260],'Ajustes da confeitaria','Edite as células em creme. Os valores iniciais são fictícios e servem para experimentar a planilha.');
settings.tabColor='#A97083';
header(settings,'A5:D5',['Parâmetro','Valor','Como preencher','']);settings.getRange('C5:D5').merge();
const drivers=[
  ['Custo fixo mensal',360,'Some aluguel, energia e demais custos fixos do mês.'],
  ['Unidades previstas por mês',600,'Some as unidades vendáveis de todas as receitas no mês.'],
  ['Valor da hora de trabalho',18,'Use o custo de uma hora de produção. Evite incluí-la novamente no custo fixo.'],
  ['Taxas sobre a venda',.05,'Some as taxas proporcionais desse canal de venda, como uma comissão de 5%.'],
  ['Margem de lucro desejada',.25,'Informe a parcela do preço final que deseja reter após os custos e as taxas.'],
];
drivers.forEach(([label,value,note],i)=>{let r=6+i;cell(settings,`A${r}`,label);cell(settings,`B${r}`,value);const rg=merged(settings,`C${r}:D${r}`,note);rg.format.wrapText=true;rg.format.rowHeightPx=35;});
input(settings,'B6:B10');settings.getRange('B6').setNumberFormat(currency);settings.getRange('B7').setNumberFormat('#,##0');settings.getRange('B8').setNumberFormat(currency);settings.getRange('B9:B10').setNumberFormat('0.0%');
numerics(settings,'B6',0);numerics(settings,'B7',1,'whole');numerics(settings,'B8',0);
settings.getRange('B9:B10').dataValidation={rule:{type:'decimal',operator:'between',formula1:0,formula2:.9999}};
cell(settings,'A12','Conferência dos ajustes');settings.getRange('B12:D12').merge();
formula(settings,'B12','=IF(COUNT(B6:B10)<>5,"Preencha os cinco valores",IF(OR(B6<0,B7<=0,B7<>INT(B7),B8<0,B9<0,B10<0),"Revise os valores informados",IF(B9+B10>=1,"Taxas e margem devem somar menos de 100%","Ok")))');
statusFormat(settings,'B12','B12','Ok');cell(settings,'A13','Custo fixo por unidade');formula(settings,'B13','=IF(B12="Ok",B6/B7,"")');settings.getRange('B13').setNumberFormat(precision);
merged(settings,'C13:D13','O rateio divide os custos fixos igualmente entre as unidades previstas.').format.wrapText=true;settings.getRange('A13').format.rowHeightPx=34;
band(settings,'A15:D15','Como cadastrar uma receita');
const instructions=[
  '1. Em Insumos, preencha o nome, a unidade, a quantidade da embalagem comprada e seu preço. Cada insumo tem um número fixo.',
  '2. Em Preços, use uma linha disponível. Informe o nome do produto, o custo de embalagem por unidade, o rendimento vendável do lote e os minutos de trabalho.',
  '3. Em Fichas, encontre o bloco de mesmo número. Digite o código e a quantidade de cada ingrediente na unidade de compra exibida.',
  '4. Volte a Preços. Se houver um aviso, revise o campo indicado. Para simular outro canal, ajuste a taxa em uma cópia da planilha.',
  'O preço sugerido cobre os custos e a taxa informada. A divisão por (1 − taxas − margem) aplica os percentuais sobre o preço final. O valor sobe até o próximo centavo quando necessário.',
  'O lucro estimado por unidade é o preço sugerido menos a taxa da venda e o custo completo. O resultado depende do volume mensal e dos custos informados.',
];
instructions.forEach((note,i)=>{const r=16+i;const rg=merged(settings,`A${r}:D${r}`,note);rg.format.wrapText=true;rg.format.rowHeightPx=39;});

base(supplies,'G',lastItem,[65,225,105,140,138,151,225],'Insumos e compras','Cadastre até 40 insumos. Para 1 kg, use 1.000 g. Para 1 litro, use 1.000 ml.');
merged(supplies,'A5:G5','Ao atualizar o preço da embalagem, os custos de todas as receitas que usam o insumo são recalculados.');
header(supplies,'A7:G7',['Código','Ingrediente','Unidade de uso','Quantidade na embalagem','Preço pago por embalagem','Custo por g, ml ou un','Conferência']);
supplies.getRange(`A${first}:A${lastItem}`).values=Array.from({length:ingredientCount},(_,i)=>[i+1]);
supplies.getRange(`B${first}:E${first+ingredients.length-1}`).values=ingredients;
input(supplies,`B${first}:E${lastItem}`);supplies.getRange(`C${first}:C${lastItem}`).dataValidation={rule:{type:'list',values:['g','ml','un']}};
supplies.getRange(`D${first}:D${lastItem}`).setNumberFormat(quantity);supplies.getRange(`E${first}:E${lastItem}`).setNumberFormat(currency);supplies.getRange(`F${first}:F${lastItem}`).setNumberFormat(precision);
sequence(supplies,'G',first,lastItem,r=>`=IF(COUNTA(B${r}:E${r})=0,"",IF(OR(NOT(ISTEXT(B${r})),LEN(TRIM(B${r}))=0),"Informe o ingrediente",IF(NOT(OR(C${r}="g",C${r}="ml",C${r}="un")),"Escolha g, ml ou un",IF(COUNT(D${r}:E${r})<>2,"Informe quantidade e preço",IF(OR(D${r}<=0,E${r}<=0),"Revise quantidade e preço","Ok")))))`);
sequence(supplies,'F',first,lastItem,r=>`=IF(G${r}="Ok",E${r}/D${r},"")`);
statusFormat(supplies,`G${first}:G${lastItem}`,`G${first}`,'Ok');supplies.freezePanes.freezeRows(7);

base(sheets,'I',lastLine,[58,210,85,192,105,87,132,125,222],'Fichas de ingredientes','Cada receita tem um bloco de 12 linhas. Preencha nele os códigos dos insumos e as quantidades usadas em um lote.');
merged(sheets,'A5:I5','Consulte os códigos na aba Insumos. A coluna Unidade mostra se a quantidade deve ser informada em gramas, mililitros ou unidades.');
header(sheets,'A7:I7',['Ficha','Receita','Código do insumo','Ingrediente','Quantidade no lote','Unidade','Custo por g, ml ou un','Custo no lote','Conferência']);
input(sheets,`C${first}:C${lastLine}`);input(sheets,`E${first}:E${lastLine}`);
sheets.getRange(`C${first}:C${lastLine}`).dataValidation={rule:{type:'whole',operator:'between',formula1:1,formula2:ingredientCount}};
numerics(sheets,`E${first}:E${lastLine}`,0);sheets.getRange(`E${first}:E${lastLine}`).setNumberFormat(quantity);sheets.getRange(`G${first}:G${lastLine}`).setNumberFormat(precision);sheets.getRange(`H${first}:H${lastLine}`).setNumberFormat(currency);
const index=(col,r)=>`INDEX('Insumos'!$${col}$${first}:$${col}$${lastItem},C${r})`;
for(let i=0;i<productCount;i++) {
  const p=first+i, start=first+i*linesPerProduct, end=start+linesPerProduct-1;
  for(let r=start;r<=end;r++) cell(sheets,`A${r}`,i+1);
  sequence(sheets,'B',start,end,()=>`=IF('Preços'!A${p}="","",'Preços'!A${p})`);
  sheets.getRange(`A${start}:I${start}`).format.borders={top:{style:'thin',color:colors.plum}};
  if(examples[i])examples[i].lines.forEach(([id,amount],j)=>{cell(sheets,`C${start+j}`,id);cell(sheets,`E${start+j}`,amount);});
}
sequence(sheets,'I',first,lastLine,r=>`=IF(COUNTA(C${r},E${r})=0,"",IF(B${r}="","Nomeie a receita em Preços",IF(NOT(ISNUMBER(C${r})),"Informe o código",IF(OR(C${r}<>INT(C${r}),C${r}<1,C${r}>${ingredientCount}),"Código inválido",IF(${index('G',r)}<>"Ok","Revise o cadastro do insumo",IF(NOT(ISNUMBER(E${r})),"Informe a quantidade",IF(E${r}<=0,"Quantidade deve ser positiva","Ok")))))))`);
for(const [dest,src] of [['D','B'],['F','C'],['G','F']])sequence(sheets,dest,first,lastLine,r=>`=IF(OR(I${r}="Ok",I${r}="Informe a quantidade",I${r}="Quantidade deve ser positiva"),${index(src,r)},"")`);
sequence(sheets,'H',first,lastLine,r=>`=IF(I${r}="Ok",E${r}*G${r},"")`);statusFormat(sheets,`I${first}:I${lastLine}`,`I${first}`,'Ok');sheets.freezePanes.freezeRows(7);

base(prices,'L',lastPrice,[206,126,125,127,116,110,112,111,96,108,205,62],'Preços por receita','Demonstração com dados fictícios. Edite as células em creme. Os valores de custo, preço e lucro são por unidade vendável.');
prices.tabColor=colors.plum;
band(prices,'A5:D5','Resultado por unidade');band(prices,'E5:H5','Composição do custo por unidade');band(prices,'I5:L5','Produção por lote');
header(prices,'A7:L7',['Produto','Preço sugerido','Lucro estimado','Custo completo','Ingredientes','Mão de obra','Custo fixo rateado','Embalagem','Rendimento (un.)','Trabalho (min)','Conferência','Ficha']);
input(prices,`A${first}:A${lastPrice}`);input(prices,`H${first}:J${lastPrice}`);
prices.getRange(`B${first}:B${lastPrice}`).format.fill=colors.result;prices.getRange(`B${first}:B${lastPrice}`).format.font={name:'Arial',size:10,bold:true,color:colors.plum};
prices.getRange(`B${first}:H${lastPrice}`).setNumberFormat(currency);prices.getRange(`I${first}:I${lastPrice}`).setNumberFormat('#,##0');prices.getRange(`J${first}:J${lastPrice}`).setNumberFormat(quantity);
numerics(prices,`I${first}:I${lastPrice}`,1,'whole');numerics(prices,`H${first}:H${lastPrice}`,0);numerics(prices,`J${first}:J${lastPrice}`,0);
for(let i=0;i<productCount;i++) {
  const r=first+i, start=first+i*linesPerProduct, end=start+linesPerProduct-1;
  const range=c=>`'Fichas'!${c}${start}:${c}${end}`;
  const used=`COUNTA(${range('C')},${range('E')})`;
  const badLines=`(${used}-2*COUNT(${range('H')}))`;
  cell(prices,`L${r}`,i+1);
  if(examples[i]){const x=examples[i];cell(prices,`A${r}`,x.name);prices.getRange(`H${r}:J${r}`).values=[[x.pack,x.yield,x.minutes]];}
  formula(prices,`K${r}`,`=IF(AND(COUNTA(A${r},H${r}:J${r})=0,${used}=0),"",IF(OR(NOT(ISTEXT(A${r})),LEN(TRIM(A${r}))=0),"Informe o nome",IF('Ajustes'!$B$12<>"Ok","Revise os ajustes",IF(COUNT(H${r}:J${r})<>3,"Complete os dados do lote",IF(OR(H${r}<0,I${r}<=0,I${r}<>INT(I${r}),J${r}<0),"Revise os dados do lote",IF(${badLines}>0,"Revise a ficha",IF(COUNT(${range('H')})=0,"Preencha a ficha","Pronto")))))))`);
  for(const [col,expression] of [['E',`SUM(${range('H')})/I${r}`],['F',`J${r}/60*'Ajustes'!$B$8/I${r}`],['G',`'Ajustes'!$B$13`],['D',`SUM(E${r}:H${r})`],['B',`ROUNDUP(ROUND(D${r}/(1-'Ajustes'!$B$9-'Ajustes'!$B$10),10),2)`],['C',`B${r}*(1-'Ajustes'!$B$9)-D${r}`]])formula(prices,`${col}${r}`,`=IF(K${r}="Pronto",${expression},"")`);
}
statusFormat(prices,`K${first}:K${lastPrice}`,`K${first}`,'Pronto');
prices.getRange(`A${first}:L${lastPrice}`).format.rowHeightPx=30;

const get=(sheet,ref)=>sheet.getRange(ref).values[0][0];
function eq(value,expected) { if(typeof expected==='number')assert.ok(typeof value==='number'&&Math.abs(value-expected)<1e-7,`esperado ${expected}; obtido ${value}`);else assert.equal(value,expected); }
book.recalculate();
const initial=prices.getRange('A8:L10').values;
console.log('Referência',JSON.stringify(initial));
for(const [i,recipe] of examples.entries()){
  const raw=recipe.lines.reduce((sum,[id,q])=>sum+q*ingredients[id-1][3]/ingredients[id-1][2],0);
  const full=raw/recipe.yield+recipe.minutes*18/60/recipe.yield+recipe.pack+.6;
  const selling=Math.ceil(Math.round(full/.7*1e10)/1e10*100-1e-9)/100;
  eq(initial[i][1],selling);eq(initial[i][2],selling*.95-full);eq(initial[i][3],full);eq(initial[i][10],'Pronto');
}
function altered(sheet,ref,test,expectedPrice,expectedStatus){const old=get(sheet,ref);cell(sheet,ref,test);book.recalculate();eq(get(prices,'B8'),expectedPrice);eq(get(prices,'K8'),expectedStatus);cell(sheet,ref,old);book.recalculate();eq(get(prices,'B8'),initial[0][1]);}
altered(supplies,'E8',8.8,2.70,'Pronto');altered(supplies,'D8',0,'','Revise a ficha');altered(supplies,'E8',null,'','Revise a ficha');altered(settings,'B10',.95,'','Revise os ajustes');altered(settings,'B7',0,'','Revise os ajustes');altered(prices,'I8',0,'','Revise os dados do lote');altered(sheets,'C8',30,'','Revise a ficha');altered(sheets,'E8',-1,'','Revise a ficha');altered(sheets,'E8',null,'','Revise a ficha');
eq(get(prices,'K11'),'');eq(get(prices,'B11'),'');
cell(prices,'A11','Receita de teste');prices.getRange('H11:J11').values=[[0,1,0]];
cell(sheets,'C44',1);cell(sheets,'E44',395);book.recalculate();
eq(get(prices,'K11'),'Pronto');eq(get(prices,'B11'),10.58);
prices.getRange('A11').clear({applyTo:'contents'});prices.getRange('H11:J11').clear({applyTo:'contents'});
sheets.getRange('C44').clear({applyTo:'contents'});sheets.getRange('E44').clear({applyTo:'contents'});book.recalculate();
eq(get(prices,'B11'),'');eq(get(prices,'K11'),'');
for(const [sheet,region,file] of [[prices,'A1:L13','precos'],[settings,'A1:D21','ajustes'],[sheets,'A1:I18','fichas'],[supplies,'A1:G21','insumos']]){
  const image=await book.render({sheetName:sheet.name,range:region,scale:1,format:'png'});
  await fs.writeFile(path.join(workDir,`${file}.png`),new Uint8Array(await image.arrayBuffer()));
}
const out = path.join(productDir, 'Precificacao de receitas.xlsx');
await (await SpreadsheetFile.exportXlsx(book)).save(out);
const inspection=out+'.inspect.ndjson';
try{await fs.rename(inspection,path.join(workDir,'exportacao.inspect.ndjson'));}catch(error){if(error.code!=='ENOENT')throw error;}
console.log('Salvo',out);

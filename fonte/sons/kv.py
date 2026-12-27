import struct,io,keyvalues3 as K
def blocos(b):
    sz,hv,rv,bo,bc=struct.unpack_from('<IHHII',b);r={}
    o=8+bo
    for i in range(bc):
        n=b[o:o+4].decode();of,s=struct.unpack_from('<II',b,o+4);r[n]=b[o+4+of:o+4+of+s];o+=12
    return sz,r
def dados(b,q='DATA'):
    return K.read(io.BytesIO(blocos(b)[1][q])).value

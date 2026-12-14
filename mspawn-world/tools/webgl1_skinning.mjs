// Headless capture only. headless-gl is WebGL 1, and three r162's skinning shader
// reads bones with texelFetch (WebGL 2). This swaps in the classic WebGL 1 lookup
// with the bone-texture size fixed in, so his rig renders the same as in a browser.
export function webgl1Skinning(THREE, scene) {
  let n = 0;
  scene.traverse((o) => { if (o.isSkinnedMesh) n = Math.max(n, o.skeleton.bones.length); });
  if (!n) return 0;
  let size = Math.sqrt(n * 4); size = Math.max(Math.ceil(size / 4) * 4, 4);   // same as Skeleton.computeBoneTexture
  const S = size.toFixed(1);
  THREE.ShaderChunk.skinning_pars_vertex = `#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		float j = i * 4.0;
		float x = mod( j, ${S} );
		float y = floor( j / ${S} );
		float d = 1.0 / ${S};
		y = d * ( y + 0.5 );
		vec4 v1 = texture2D( boneTexture, vec2( d * ( x + 0.5 ), y ) );
		vec4 v2 = texture2D( boneTexture, vec2( d * ( x + 1.5 ), y ) );
		vec4 v3 = texture2D( boneTexture, vec2( d * ( x + 2.5 ), y ) );
		vec4 v4 = texture2D( boneTexture, vec2( d * ( x + 3.5 ), y ) );
		return mat4( v1, v2, v3, v4 );
	}
#endif`;
  return size;
}

// Compute-only queue. Resolve nearest depth, then primitive ID, then shade.
 auto shadowBuf=buffer(nullptr,VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,SH*SH*4);
 auto depthBuf=buffer(nullptr,VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,W*H*4);
 auto ids=buffer(nullptr,VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,W*H*4);
 for(auto b:{shadowBuf,depthBuf,ids})memset(b.ptr,255,b.size);
 Buffer inputs[]={verts,inst,shadowBuf,depthBuf,ids,read};
 VkDescriptorSetLayoutBinding bindings[7]{};
 for(uint32_t j=0;j<7;j++)bindings[j]={j,j?VK_DESCRIPTOR_TYPE_STORAGE_BUFFER:VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,1,VK_SHADER_STAGE_COMPUTE_BIT,nullptr};
 VkDescriptorSetLayoutCreateInfo dl{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO,nullptr,0,7,bindings};
 VkDescriptorSetLayout layout;OK(vkCreateDescriptorSetLayout(d,&dl,nullptr,&layout));
 VkDescriptorPoolSize cap[]={{VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,1},{VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,6}};
 VkDescriptorPoolCreateInfo pc{VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO,nullptr,0,1,2,cap};
 VkDescriptorPool dp;OK(vkCreateDescriptorPool(d,&pc,nullptr,&dp));
 VkDescriptorSetAllocateInfo sa{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO,nullptr,dp,1,&layout};
 VkDescriptorSet ds;OK(vkAllocateDescriptorSets(d,&sa,&ds));
 struct Params {Camera cam;uint32_t count,pad,tri,obj;};
 Params args{{0,-2.68f,1.64f,0,1,.035f,-.072f,1.32f,-.65f,.62f,.46f,0}};
 if(argc==8)args.cam={float(atof(argv[1])),float(atof(argv[2])),float(atof(argv[3])),0,1,float(atof(argv[4])),float(atof(argv[5])),float(atof(argv[6])),-.65f,.62f,.46f,0};
 VkPushConstantRange push{VK_SHADER_STAGE_COMPUTE_BIT,0,sizeof(args)};
 VkPipelineLayoutCreateInfo li{VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,nullptr,0,1,&layout,1,&push};
 VkPipelineLayout pl;OK(vkCreatePipelineLayout(d,&li,nullptr,&pl));
 VkSamplerCreateInfo sc{VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO};sc.magFilter=sc.minFilter=VK_FILTER_LINEAR;
 sc.mipmapMode=VK_SAMPLER_MIPMAP_MODE_LINEAR;sc.maxLod=10;
 VkSampler sampler;OK(vkCreateSampler(d,&sc,nullptr,&sampler));
 VkDescriptorImageInfo im{sampler,tex.view,VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL};
 for(uint32_t j=0;j<7;j++){
  VkWriteDescriptorSet wr{VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET,nullptr,ds,j,0,1,bindings[j].descriptorType,&im};
  VkDescriptorBufferInfo info{};
  if(j){info={inputs[j-1].id,0,VK_WHOLE_SIZE};wr.pBufferInfo=&info;}
  vkUpdateDescriptorSets(d,1,&wr,0,nullptr);
 }
 ifstream shader("field.comp.spv",ios::binary|ios::ate);assert(shader);
 vector<uint32_t> code(size_t(shader.tellg())/4);shader.seekg(0);shader.read((char*)code.data(),code.size()*4);
 VkShaderModuleCreateInfo sm{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,nullptr,0,code.size()*4,code.data()};
 VkShaderModule shaderModule;OK(vkCreateShaderModule(d,&sm,nullptr,&shaderModule));
 VkComputePipelineCreateInfo ci{VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO};
 ci.stage={VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,nullptr,0,VK_SHADER_STAGE_COMPUTE_BIT,shaderModule,"main"};
 ci.layout=pl;
 VkPipeline pipe;OK(vkCreateComputePipelines(d,VK_NULL_HANDLE,1,&ci,nullptr,&pipe));
 for(int step=0;step<4;step++){
  args.cam.pass=step;
  start();
  vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pipe);
  vkCmdBindDescriptorSets(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pl,0,1,&ds,0,nullptr);
  for(auto draw:draws){
   args.count=draw.vertexCount/3;args.tri=draw.firstVertex/3;args.obj=draw.firstInstance;
   assert(args.obj+draw.instanceCount<=4096 && args.tri+args.count<1048576);
   vkCmdPushConstants(cmd,pl,push.stageFlags,0,sizeof(args),&args);
   if(step==3){vkCmdDispatch(cmd,W/64,H,1);break;}
   vkCmdDispatch(cmd,(args.count+63)/64,draw.instanceCount,1);
  }
  VkMemoryBarrier mb{VK_STRUCTURE_TYPE_MEMORY_BARRIER,nullptr,VK_ACCESS_SHADER_WRITE_BIT,VK_ACCESS_SHADER_READ_BIT|VK_ACCESS_SHADER_WRITE_BIT|VK_ACCESS_HOST_READ_BIT};
  vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT|VK_PIPELINE_STAGE_HOST_BIT,0,1,&mb,0,nullptr,0,nullptr);
  const char* labels[]={"light depth","camera depth","visible triangles","PBR"};
  submit(labels[step]);
 }
 ofstream out(argc==8?argv[7]:"out/compute.raw",ios::binary);
 out.write((char*)read.ptr,read.size);out.close();assert(out);
 vkDestroyPipeline(d,pipe,nullptr);vkDestroyShaderModule(d,shaderModule,nullptr);
 vkDestroyCommandPool(d,pool,nullptr);vkDestroyDescriptorPool(d,dp,nullptr);vkDestroySampler(d,sampler,nullptr);
